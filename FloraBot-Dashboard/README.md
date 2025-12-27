

# FloraBot Dashboard

**AI-powered tomato growth management system** that provides real-time fertilizer and irrigation recommendations based on growth stage, soil conditions, and plant stress indicators.

## Benefits

- 🌱 **Optimized Growth** - Science-based recommendations tailored to each growth stage
- 💧 **Water Efficiency** - Prevent over/under-watering with stress-based irrigation guidance
- 🧪 **Nutrient Management** - Apply the right fertilizer amounts at the right time
- 📊 **Visual Analytics** - Track plant health, soil conditions, and resource usage over time
- 🎯 **Predictive Modeling** - Simulate full growing seasons to plan ahead

## Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Run the Dashboard

```bash
python app.py
```

Then open your browser to `http://localhost:5000`

## How It Works

1. **Initialize** - Set your planting date to start a new growing season
2. **Get Recommendations** - Receive AI-driven fertilizer and irrigation advice based on current crop state
3. **Track Progress** - Monitor growth metrics, soil nutrients, and water levels in real-time
4. **Simulate Ahead** - Run future scenarios to optimize your management strategy

## Key Features

- **Real-time Decision Support** - Get immediate recommendations for current crop conditions
- **Growth Stage Tracking** - Automatically adjusts advice as plants progress from vegetative to fruiting to ripening
- **Stress Detection** - Identifies water and nitrogen stress before visible symptoms appear
- **Historical Logging** - Review past management decisions and their outcomes
- **Full Season Simulation** - Test different management strategies before applying them

## API Endpoints

- `POST /api/init` - Start new growing season
- `GET /api/recommendation` - Get current management recommendations
- `POST /api/advance` - Advance simulation by specified days
- `POST /api/simulate-season` - Run complete season simulation

## Tech Stack

Flask • Python • Realistic Plant Growth Modeling • Data Visualization
