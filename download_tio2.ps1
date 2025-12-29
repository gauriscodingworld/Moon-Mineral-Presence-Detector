# PowerShell script to download TiO2 dataset from Zenodo
# Note: This is a large file (23.9 GB), ensure you have sufficient space and bandwidth

$dataDir = "data"
if (-not (Test-Path $dataDir)) {
    New-Item -ItemType Directory -Path $dataDir
}

Write-Host "Downloading TiO2 dataset from Zenodo..."
Write-Host "Warning: This is a large file (23.9 GB). Download may take a long time."
Write-Host ""

$tio2Url = "https://zenodo.org/record/15742802/files/CNN%20TiO2.tif"
$outputFile = "$dataDir\tio2.tif"

try {
    Write-Host "Starting download..."
    Write-Host "URL: $tio2Url"
    Write-Host "Output: $outputFile"
    Write-Host ""
    
    # Use Invoke-WebRequest with progress
    $ProgressPreference = 'Continue'
    Invoke-WebRequest -Uri $tio2Url -OutFile $outputFile -UseBasicParsing
    
    Write-Host ""
    Write-Host "✓ TiO2 dataset downloaded successfully!"
    Write-Host "File saved to: $outputFile"
} catch {
    Write-Host ""
    Write-Host "✗ Failed to download TiO2 dataset: $_"
    Write-Host ""
    Write-Host "Alternative: You can manually download from:"
    Write-Host "https://zenodo.org/records/15742802"
    Write-Host "And save it as: $outputFile"
}

