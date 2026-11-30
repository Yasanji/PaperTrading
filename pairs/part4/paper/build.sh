#!/bin/sh
# Build the PDF from paper.md (figures fig1-4.png in this folder).
set -e
cd "$(dirname "$0")"
pandoc paper.md -o paper.pdf --pdf-engine=xelatex
