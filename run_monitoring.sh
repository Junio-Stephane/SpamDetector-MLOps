#!/bin/sh
# Usage : ./run_monitoring.sh [historique|derive|production]
cd "$(dirname "$0")" || exit 1
source="${1:-historique}"
python src/monitoring.py --source "$source" || exit 1
rapport="reports/monitoring_report_$source.html"
[ "$source" = historique ] && rapport="reports/monitoring_report.html"
xdg-open "$rapport"
