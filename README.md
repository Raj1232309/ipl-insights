# IPL by the Numbers: 2015–2019 Data Story 🏏

A deep dive into 5 years of Indian Premier League (IPL) data using Python, Pandas, and Chart.js.

## Overview
This project transforms a massive 17MB dataset containing **70,208 ball-by-ball deliveries** across **298 matches** into a fast, interactive, and beautifully animated browser dashboard.

The data processing pipeline is built in Python, while the visualization is driven entirely by vanilla HTML/CSS and Chart.js, making it extremely lightweight to serve.

## Features
- ✨ **Data Pipeline:** Python scripts (`extract_data.py`) use Pandas to clean, aggregate, and validate the CSV data before exporting an optimized JSON payload for the frontend.
- 📈 **Interactive Visualizations:** Chart.js powers visualizations covering match-winner toss correlations, over-by-over scoring curves, top player leaderboards, and dismissal types.
- 🏏 **Season Spotlight:** A dedicated section that drills into each specific season (2015-2019), highlighting the Tournament Winner, Orange Cap, Purple Cap, and per-season stats.
- 🎯 **Phase Breakdown:** See exactly where matches are won and lost with detailed run and wicket tracking across the Powerplay, Middle Overs, and Death Overs.
- 🏆 **Franchise Leaderboard:** Tracks total match victories for all active IPL teams across the five-year span.

## How to Run Locally

Because the dashboard fetches data dynamically from a local JSON file, it needs to be served via a local web server (to bypass browser CORS restrictions).

1. Clone the repository:
   ```bash
   git clone https://github.com/Raj1232309/IPL.git
   cd IPL
   ```

2. Start a local Python server:
   ```bash
   python -m http.server 8000
   ```

3. Open your browser and navigate to:
   [http://localhost:8000/index.html](http://localhost:8000/index.html)

## Technologies Used
- **Backend/Data Analysis:** Python 3, Pandas, NumPy
- **Frontend:** HTML5, CSS3 (Glassmorphism design), JavaScript
- **Visualization:** Chart.js
- **Testing:** Python `unittest` framework

## Made By
Built by **Shriyans Raj** for a Hackathon.
