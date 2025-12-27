using System.Linq;
using UnityEngine;
using UnityEngine.UI;
using TMPro;

public class PlantGrowthHUD : MonoBehaviour
{
    [Header("UI")]
    [SerializeField] TMP_Dropdown ddPlants;
    [SerializeField] Toggle togAllPlants;          // NEW ― check-mark
    [SerializeField] TMP_Text txtEpisode;
    [SerializeField] TMP_Text txtStats;
    [SerializeField] Slider episodeSlider;
    [SerializeField] Button btnLoad;
    [SerializeField] Button btnPrev;
    [SerializeField] Button btnNext;
    [SerializeField] Button btnPlay;
    [SerializeField] TMP_Text lblPlay;
    [SerializeField] float autoInterval = 1f;

    PlantGrowth[] plants;
    PlantGrowth active;

    /* ───────────────────────── initialisation ───────────────────────── */

    void Awake()
    {
        plants = GameObject.FindGameObjectsWithTag("Plant")
                           .Select(o => o.GetComponent<PlantGrowth>())
                           .Where(p => p != null).ToArray();

        ddPlants.ClearOptions();
        ddPlants.AddOptions(plants.Select(p => p.name).ToList());
        ddPlants.onValueChanged.AddListener(SetActivePlant);

        if (episodeSlider != null)
            episodeSlider.onValueChanged.AddListener(OnSliderValueChanged);

        btnLoad.onClick.AddListener(OnLoadCsv);
        btnPrev.onClick.AddListener(() => active?.Step(-1));
        btnNext.onClick.AddListener(() => active?.Step(+1));
        btnPlay.onClick.AddListener(TogglePlay);

        // start with first plant selected
        SetActivePlant(0);
    }

    /* ───────────────────────── every-frame HUD refresh ───────────────────────── */

    void Update()
    {
        // When “all plants” mode is enabled we still show the stats of the dropdown-selected plant.
        if (active == null) return;

        txtEpisode.text = active.CurrentEpisodeString;
        txtStats.text = active.CurrentStats;
        lblPlay.text = AllPlaying() ? "Pause" : "Play";

        if (episodeSlider != null && !active.isPlaying)
            episodeSlider.SetValueWithoutNotify(active.episodeIndex);
    }

    /* ───────────────────────── helpers ───────────────────────── */

    bool UseAllPlants => togAllPlants != null && togAllPlants.isOn;

    bool AllPlaying() => UseAllPlants
        ? plants.All(p => p.isPlaying)
        : active != null && active.isPlaying;

    /* ───────────────────────── plant selection ───────────────────────── */

    void SetActivePlant(int i)
    {
        if (active != null) active.OnCsvLoaded -= SetupSlider;

        active = i >= 0 && i < plants.Length ? plants[i] : null;

        if (active != null)
        {
            active.OnCsvLoaded += SetupSlider;
            SetupSlider();
        }
    }

    /* ───────────────────────── slider ───────────────────────── */

    /* ───────────────────────── slider ───────────────────────── */

    void OnSliderValueChanged(float value)
    {
        int episode = (int)value;

        if (UseAllPlants)
        {
            // Apply the scroll position to every plant that is NOT currently playing
            foreach (var p in plants)
                if (!p.isPlaying)
                    p.GoToEpisode(episode);
        }
        else
        {
            if (active != null && !active.isPlaying)
                active.GoToEpisode(episode);
        }
    }


    void SetupSlider()
    {
        if (episodeSlider == null || active == null) return;

        int n = active.EpisodeCount;
        episodeSlider.gameObject.SetActive(n > 0);
        if (n > 0)
        {
            episodeSlider.minValue = 0;
            episodeSlider.maxValue = n - 1;
            episodeSlider.wholeNumbers = true;
        }
    }

    /* ───────────────────────── file loading ───────────────────────── */

    void OnLoadCsv()
    {
#if UNITY_EDITOR
        string path = UnityEditor.EditorUtility.OpenFilePanel("CSV", "", "csv");
        if (string.IsNullOrEmpty(path)) return;

        if (UseAllPlants)
            foreach (var p in plants) p.LoadCsv(path);
        else
            active?.LoadCsv(path);
#else
        // add standalone file-browser logic here
#endif
    }

    /* ───────────────────────── play / pause ───────────────────────── */

    /* ───────────────────────── play / pause ───────────────────────── */

    void TogglePlay()
    {
        if (UseAllPlants)
        {
            // Read the episode you picked in the slider (falls back to 0 if nothing selected yet).
            int currentEpisode = active != null ? active.episodeIndex : 0;

            // Make sure every plant is at that same episode               ← no more hard-reset to 0
            foreach (var p in plants)
                p.GoToEpisode(currentEpisode);

            // Now start / pause them together
            foreach (var p in plants)
                p.TogglePlay(autoInterval);
        }
        else
        {
            active?.TogglePlay(autoInterval);
        }
    }

}
