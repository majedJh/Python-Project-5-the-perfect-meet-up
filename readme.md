# Meetup Point Planner (EPR-07)

A team command-line utility developed for the "Introduction to Programming" (EPR) course at Goethe University Frankfurt (Winter Semester 2026/27). It helps a study group choose a fair meeting location by loading participant and venue data from a CSV file, filtering venues by overlapping availability windows, computing both the Min-Sum (lowest total distance) and Minimax (lowest maximum distance) options using the Haversine formula, and exporting the results as a styled KML file for map visualization.

**Date:** [18/12/2026]

## Table of contents

- [Overview](#overview)
  - [Functionality](#functionality)
  - [Screenshot](#screenshot)
- [Build process](#build-process)
  - [Built with](#built-with)
  - [What I learned](#what-i-learned)
  - [Continued development](#continued-development)

## Overview

### Functionality

- **CSV data loading (`load_data`):**
  - Parses a semicolon-delimited UTF-8 CSV file (`meetup.csv` by default) organized into `[STUDENTS]` and `[CANDIDATES]` sections, skipping empty lines.
  - Returns a `(students, candidates)` tuple where students are stored as nested dictionaries (`lat`, `lon`, `time`) and candidate venues as tuples (`name`, `lat`, `lon`, `start`, `end`).
- **Distance calculation (`distance`):**
  - Computes the great-circle straight-line distance in kilometers between two latitude/longitude coordinates using the Haversine formula (with Earth radius `6371` km) and accepts an optional `mode="air"` parameter.
- **Time-window filtering (`filter_by_time`):**
  - Determines the common availability window across all students (`latest_start` to `earliest_end`) and returns `[]` if there is no overlap.
  - Filters candidate venues whose opening hours overlap with that shared window using lexicographical `HH:MM` comparisons.
- **Optimization strategies:**
  - `find_min_sum(candidates, students)` sums the distances to all students for each venue and returns the place with the lowest total distance (or `None` if either collection is empty).
  - `find_better(place_a, place_b, students)` compares two venues by their distance to the farthest student.
  - `find_optimal_recursive(candidates, students)` applies divide-and-conquer recursion to solve the Minimax problem, minimizing the longest single commute so no student has a disproportionately long trip.
- **KML map export (`export_kml` and helpers):**
  - Assembles a KML 2.2 XML document using dedicated builders for styles (`build_style`, `build_styles_block`), placemarks (`build_point_placemark`, `build_points_placemarks`), routes (`build_route_placemark`, `build_routes_placemarks`), and the document wrapper (`build_kml_document`).
  - Converts coordinate ordering from Python's `(lat, lon)` to KML's `(lon, lat, 0)`, styles student pins (blue), the Min-Sum venue (red), and the Minimax venue (green) using AABBGGRR hex colors, draws `LineString` routes from each student to the Minimax meeting point, and writes `<filename>.kml`.
- **Main pipeline and tests (`run_planner` and `__main__`):**
  - `run_planner(filepath)` executes the load, filter, optimize, and export (`myKml.kml`) flow and prints both optimal venues with distances formatted to two decimal places (or an error message if no candidate fits).
  - Includes inline test blocks (three test cases each across 13 functions, including sample `.kml` exports) before running `run_planner("meetup.csv")`.

### Screenshot

![Project screenshot](screenshots/Screenshot%202026-12-24%20160925.png)

## Build process

### Built with

- Python 3.1x (standard library only)
- `csv` (standard library)
- KML 2.2 (XML output format)

### What I learned

- Parsing sectioned, semicolon-delimited CSV files into structured dictionaries and tuples using Python's `csv.reader` and section-state tracking (`active_section`).
- Computing great-circle distances on a sphere with the Haversine formula rather than Euclidean distance.
- Contrasting Min-Sum (total distance) and Minimax (maximum distance) optimization goals and implementing Minimax with divide-and-conquer recursion.
- Avoiding coordinate-order mistakes when exporting map data (Python `(lat, lon)` versus KML `(lon, lat, 0)`) and decomposing XML/KML output into small, reusable string-builder helpers.
- Structuring systematic inline test cases covering normal inputs, boundary values, and empty collections.

### Continued development

- Implement additional travel modes (such as walking, cycling, or driving with detour factors and speed-based travel times) and topographical heuristics like river crossings.
- Improve input validation, time-boundary handling, and edge-case protection (such as file errors and XML special characters in names).
- Make output paths and route display options configurable, and migrate manual print-based tests to automated assertions.
