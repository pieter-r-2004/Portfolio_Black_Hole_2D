# Black Hole 2D

## What it is

A 2D black hole simulation made with Pygame. A glowing black hole sits in the middle of a star field while thousands of debris particles spiral inward and heat up as they get closer.

## What I did

I drew the star field once onto a separate surface for performance, built the glow effect and the spiralling, colour-shifting debris, and added a simple gravity model. Click anywhere to drop an object, then use the sliders for gravity, rotation and mass to see how it gets pulled in or swung around the black hole.

## When I did this

Year 1, while learning Python.

## Running it

```sh
python -m pip install -r requirements.txt
python black_hole_2d.12.py
```

It opens a window the size of your screen; close the window to quit.
