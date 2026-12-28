#!/bin/bash
set -eu
mkdir -p work
clang++ -std=c++17 -O2 -fobjc-arc -framework Foundation -framework Metal -framework MetalKit src/film.mm -o work/film
mkdir -p work/portrait
clang++ -std=c++17 -O2 -fobjc-arc -framework Foundation -framework Metal -framework MetalKit src/portrait.mm -o work/portrait/render
