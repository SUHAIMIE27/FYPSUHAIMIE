#!/bin/bash
set -e

# Ensure we are in the script's directory (writing/)
cd "$(dirname "$0")"

# Create output directory
mkdir -p out

# Build sequence
echo "Running XeLaTeX (Pass 1)..."
xelatex -interaction=nonstopmode -halt-on-error -synctex=1 -file-line-error -output-directory=out main.tex > /dev/null

echo "Running Biber..."
biber --input-directory=out --output-directory=out main > /dev/null

echo "Running XeLaTeX (Pass 2)..."
xelatex -interaction=nonstopmode -halt-on-error -synctex=1 -file-line-error -output-directory=out main.tex > /dev/null

echo "Running XeLaTeX (Pass 3)..."
xelatex -interaction=nonstopmode -halt-on-error -synctex=1 -file-line-error -output-directory=out main.tex > /dev/null

echo "Build complete. PDF is in writing/out/main.pdf"
