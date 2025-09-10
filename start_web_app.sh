#!/bin/bash
echo "Starting Stock Control System Web Interface..."
echo
echo "Setting up sample data..."
python setup_sample_data.py
echo
echo "Launching Streamlit application..."
echo
echo "Open your web browser and go to: http://localhost:8501"
echo
streamlit run streamlit_app.py
