using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;

public class PlantGrowth : MonoBehaviour
{
    // Event to notify subscribers (like the HUD) that a new CSV has been loaded.
    public event Action OnCsvLoaded;

    /* ─── state ─────────────────────────── */
    public string csvPath;
    public bool isPlaying { get; private set; }
    public int episodeIndex { get; private set; }
    public int EpisodeCount => episodes.Count;

    readonly List<EpisodeData> episodes = new();
    Coroutine playCo;

    [Header("Score Feedback Colors")]
    [SerializeField] Color positiveScoreColor = Color.green;
    [SerializeField] Color negativeScoreColor = Color.red;
    private float colorFlashDuration = 0.3f;

    // --- Material and Renderer variables ---
    private Renderer plantRenderer;
    private MaterialPropertyBlock propBlock;
    private Color defaultColor;
    private Coroutine colorFlashCoroutine;

    // This property calculates the growth percentage based on the current episode.
    // It is part of the PlantGrowth class and available to all its methods.

    //note


    public float GrowthPercent
    {
        get
        {
            if (episodes.Count < 2) return 0f;
            float pct = (float)episodeIndex / (episodes.Count - 1);
            return Mathf.Clamp01(pct) * 100f;
        }
    }

    const float Y_MIN = 5.70f;
    const float Y_MAX = 6.037875f;

    void Awake()
    {
        plantRenderer = GetComponentInChildren<Renderer>();
        propBlock = new MaterialPropertyBlock();

        if (plantRenderer != null)
        {
            defaultColor = plantRenderer.material.color;
        }
        else
        {
            Debug.LogError("PlantGrowth Error: No Renderer found on this GameObject or its children. Color changing will not work.");
        }
    }

    public void LoadCsv(string path)
    {
        episodes.Clear();
        csvPath = path;

        using var fs = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite);
        using var r = new StreamReader(fs);

        r.ReadLine();
        while (!r.EndOfStream)
        {
            var line = r.ReadLine();
            if (!string.IsNullOrWhiteSpace(line))
                episodes.Add(EpisodeData.Parse(line));
        }
        episodeIndex = 0;

        // This must be called *after* episodes are loaded but *before* the event fires.
        UpdateVisual();

        OnCsvLoaded?.Invoke();
    }

    public void Step(int delta)
    {
        if (episodes.Count == 0) return;
        episodeIndex = Mathf.Clamp(episodeIndex + delta, 0, episodes.Count - 1);
        UpdateVisual();
    }

    public void GoToEpisode(int index)
    {
        if (episodes.Count == 0) return;
        episodeIndex = Mathf.Clamp(index, 0, episodes.Count - 1);
        UpdateVisual();
    }

    public void TogglePlay(float interval)
    {
        if (isPlaying)
        {
            if (playCo != null) StopCoroutine(playCo);
            playCo = null;
            isPlaying = false;
        }
        else
        {
            if (episodes.Count == 0)
            {
                Debug.LogWarning($"{name}: No CSV loaded – cannot play");
                return;
            }
            playCo = StartCoroutine(Play(interval));
            isPlaying = true;
        }
    }

    public string CurrentEpisodeString =>
        episodes.Count == 0 ? "—" : $"Episode: {episodeIndex + 1}/{episodes.Count}";

    public string CurrentStats
    {
        get
        {
            if (episodes.Count == 0) return "Growth : 0 %";
            // The 'GrowthPercent' property is correctly accessed here.
            return episodes[episodeIndex].ToPrettyString() +
                   $"\nGrowth : {GrowthPercent:F0} %";
        }
    }

    IEnumerator Play(float s)
    {
        while (true)
        {
            Step(+1);
            if (episodeIndex >= episodes.Count - 1)
            {
                isPlaying = false;
                playCo = null;
                yield break;
            }
            yield return new WaitForSeconds(s);
        }
    }

    void FlashColor(Color flashColor)
    {
        if (plantRenderer == null) return;
        if (colorFlashCoroutine != null) StopCoroutine(colorFlashCoroutine);
        colorFlashCoroutine = StartCoroutine(FlashColorRoutine(flashColor));
    }

    IEnumerator FlashColorRoutine(Color flashColor)
    {
        propBlock.SetColor("_Color", flashColor);
        plantRenderer.SetPropertyBlock(propBlock);
        yield return new WaitForSeconds(colorFlashDuration);
        propBlock.SetColor("_Color", defaultColor);
        plantRenderer.SetPropertyBlock(propBlock);
        colorFlashCoroutine = null;
    }

    void UpdateVisual()
    {
        // The 'GrowthPercent' property is correctly accessed here.
        float t = GrowthPercent / 100f;
        Vector3 lp = transform.localPosition;
        lp.y = Mathf.Lerp(Y_MIN, Y_MAX, t);
        transform.localPosition = lp;

        if (episodes.Count > 0)
        {
            float currentScore = episodes[episodeIndex].Scores;
            if (currentScore >= 0)
            {
                FlashColor(positiveScoreColor);
            }
            else
            {
                FlashColor(negativeScoreColor);
            }
        }
    }

    readonly struct EpisodeData
    {
        public readonly float Scores, List_eps, N_amount_list, W_amount_list, Yield_list;
        EpisodeData(string[] c)
        {
            Scores = float.Parse(c[0], CultureInfo.InvariantCulture);
            List_eps = float.Parse(c[1], CultureInfo.InvariantCulture);
            N_amount_list = float.Parse(c[2], CultureInfo.InvariantCulture);
            W_amount_list = float.Parse(c[3], CultureInfo.InvariantCulture);
            Yield_list = float.Parse(c[4], CultureInfo.InvariantCulture);
        }
        public static EpisodeData Parse(string l) => new(l.Split(','));
        public string ToPrettyString() =>
            $"Scores: {Scores:F2}\n" +
            $"Epsilon: {List_eps:F3}\n" +
            $"N Amount: {N_amount_list} g/m²\n" +
            $"W Amount: {W_amount_list} mm\n" +
            $"Yield: {Yield_list:F2} g/m²";
    }
}