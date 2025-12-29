🌑 Lunar Crater Mineral Intelligence System
AI-Based Mineral Analysis for Safe Lunar Landing
🚀 Project Story

Landing on the Moon is not just about finding flat ground — it’s about understanding what lies beneath.

This project uses Artificial Intelligence and lunar imagery to analyze mineral composition inside lunar craters, helping determine whether a region is safe for spacecraft landing.

This repository focuses on the Mineral Presence Analysis module, one of three core components in a complete lunar crater analysis system:

Crater Detection

Crater Depth & Height Estimation

Mineral Presence & Terrain Safety Analysis (this module)

🎯 What Does This Model Do?

This model answers a critical question:

“Is this crater region geologically safe to land on?”

To answer this, the system:

Predicts FeO (Iron Oxide) and TiO₂ (Titanium Dioxide) from lunar images

Classifies the surface as:

Highland

Mare Basalt

Transitional

Provides a landing safety interpretation based on mineral composition

🛰️ Dataset Used

NASA / USGS Clementine UVVIS GeoTIFF (.tif) datasets

Scientific-grade lunar surface reflectance and mineral abundance maps

Image format: GeoTIFF (.tif)

⚠️ Note:
The dataset contains real planetary data but includes noise and resolution limits.
This project prioritizes scientific workflow and reasoning over absolute mineral accuracy.

🧠 How It Works (Simple Flow)

Load lunar .tif images using rasterio

Extract a 256 × 256 pixel patch from a crater region

Normalize image values for stable learning

Pass the patch into a CNN-based regression model

Predict:

FeO %

TiO₂ %

Classify terrain and infer landing safety

🧪 Why Minerals Matter

Mineral composition reveals the Moon’s geological history:

Low FeO & TiO₂

Ancient crust

Hard, stable surface

Safest for landing

High FeO & TiO₂

Volcanic lava plains

Uneven or fractured surface

Moderate landing risk

📊 Terrain Classification Logic
Terrain Type	Mineral Levels	Landing Safety
Highland	Very Low FeO & TiO₂	✅ Safe
Mare Basalt	High FeO or TiO₂	⚠️ Moderate
Transitional	Mixed values	⚠️ Moderate
🚧 Current Project Status

🔬 Active Research & Development

FeO prediction pipeline implemented

TiO₂ model training is still in progress

Accuracy tuning and validation ongoing

Model behavior improving with continued training

Predictions may currently be conservative due to early-stage training and normalization.

🌌 Why This Project Is Interesting

Uses real NASA/USGS lunar data

Applies deep learning to planetary science

Simulates real mission planning decisions

Bridges AI, space exploration, and geology

📌 Disclaimer

This project is developed for academic and research purposes only.
It demonstrates methodology and reasoning, not mission-grade landing certification.
