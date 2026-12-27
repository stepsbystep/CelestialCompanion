#!/bin/sh

# Clone the repository if the folder is empty
#if [ -z "$(ls -A /app)" ]; then
#    echo "Cloning repository..."
#    git clone $REPO_URL .
#fi

# Install dependencies found in the cloned repo
if [ -f "requirements.txt" ]; then
    pip install --no-cache-dir -r requirements.txt
fi

# Run the Streamlit application
exec streamlit run CelestialCompanion.py --server.port=8501 --server.address=0.0.0.0
