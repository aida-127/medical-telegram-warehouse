# Setup script for Medical Telegram Warehouse using Conda

Write-Host "Setting up Medical Telegram Warehouse environment..." -ForegroundColor Green

# Check if conda is available
if (!(Get-Command conda -ErrorAction SilentlyContinue)) {
    Write-Host "Conda not found! Please install Miniconda or Anaconda first." -ForegroundColor Red
    exit 1
}

# Create environment
Write-Host "Creating conda environment 'medical-warehouse'..." -ForegroundColor Yellow
conda create -n medical-warehouse python=3.11 -y

# Activate environment
Write-Host "Activating environment..." -ForegroundColor Yellow
conda activate medical-warehouse

# Install conda packages
Write-Host "Installing conda packages..." -ForegroundColor Yellow
conda install -c conda-forge 
    pandas=2.0 
    numpy=1.24 
    python-dotenv=1.0 
    jupyter=1.0 
    ipython=8.14 
    pip=23.2 
    sqlalchemy=2.0 
    alembic=1.12 
    psycopg2=2.9 
    opencv=4.8 
    pillow=10.0 
    pytest=7.4 
    black=23.9 
    flake8=6.1 -y

# Install pip packages
Write-Host "Installing pip packages..." -ForegroundColor Yellow
pip install 
    telethon==1.28.5 
    python-telegram-bot==20.3 
    pydantic==2.0.3 
    pydantic-settings==2.1.0 
    loguru==0.7.2 
    fastapi==0.104.1 
    uvicorn[standard]==0.24.0 
    redis==5.0.1 
    aiohttp==3.8.5

# Create environment.yml for reproducibility
Write-Host "Creating environment.yml..." -ForegroundColor Yellow
@'
name: medical-warehouse
channels:
  - conda-forge
  - defaults
dependencies:
  - python=3.11
  - pandas=2.0
  - numpy=1.24
  - python-dotenv=1.0
  - jupyter=1.0
  - sqlalchemy=2.0
  - alembic=1.12
  - psycopg2=2.9
  - opencv=4.8
  - pillow=10.0
  - pytest=7.4
  - black=23.9
  - flake8=6.1
  - pip=23.2
  - pip:
    - telethon==1.28.5
    - python-telegram-bot==20.3
    - pydantic==2.0.3
    - pydantic-settings==2.1.0
    - loguru==0.7.2
    - fastapi==0.104.1
    - uvicorn[standard]==0.24.0
    - redis==5.0.1
    - aiohttp==3.8.5
'@ | Out-File -FilePath environment.yml -Encoding utf8

Write-Host "
Environment setup complete!" -ForegroundColor Green
Write-Host "To activate: conda activate medical-warehouse" -ForegroundColor Cyan
Write-Host "To deactivate: conda deactivate" -ForegroundColor Cyan
