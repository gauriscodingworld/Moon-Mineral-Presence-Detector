# PowerShell script to download Moon Clementine datasets
# This script downloads the datasets with proper error handling

$dataDir = "data"
if (-not (Test-Path $dataDir)) {
    New-Item -ItemType Directory -Path $dataDir
}

Write-Host "Downloading Moon Clementine datasets..."
Write-Host "Note: These are large files. Ensure you have sufficient space and bandwidth."
Write-Host ""

# Remove corrupted files if they exist
if (Test-Path "$dataDir\moon_img.tif") {
    Write-Host "Removing existing moon_img.tif (may be corrupted)..."
    Remove-Item "$dataDir\moon_img.tif" -Force
}

if (Test-Path "$dataDir\feo.tif") {
    Write-Host "Removing existing feo.tif (may be corrupted)..."
    Remove-Item "$dataDir\feo.tif" -Force
}

# Download moon image (4 GB file)
Write-Host "=========================================="
Write-Host "Downloading moon_img.tif (4 GB)..."
Write-Host "This may take a long time depending on your connection."
Write-Host "=========================================="
$moonUrl = "https://planetarymaps.usgs.gov/mosaic/Lunar_Clementine_UVVIS_750nm_Global_Mosaic_118m_v2.1.tif"
$moonFile = "$dataDir\moon_img.tif"

try {
    Write-Host "Starting download (this will run in the background)..."
    Write-Host "You can check progress by monitoring the file size in the data folder."
    Write-Host ""
    
    # Use Start-Job for background download, or direct download with timeout
    $ProgressPreference = 'SilentlyContinue'
    $webClient = New-Object System.Net.WebClient
    $webClient.DownloadFile($moonUrl, $moonFile)
    $webClient.Dispose()
    
    Write-Host ""
    Write-Host "✓ moon_img.tif downloaded successfully!"
    $size = (Get-Item $moonFile).Length / 1GB
    Write-Host "  File size: $([math]::Round($size, 2)) GB"
    
    # Verify file is complete (should be around 4 GB)
    if ($size -lt 3.5) {
        Write-Host "  WARNING: File size seems too small. Download may be incomplete."
        Write-Host "  Expected: ~4 GB, Got: $([math]::Round($size, 2)) GB"
    }
} catch {
    Write-Host ""
    Write-Host "✗ Failed to download moon_img.tif: $_"
    Write-Host ""
    Write-Host "RECOMMENDED: Download manually using a browser or download manager:"
    Write-Host "https://planetarymaps.usgs.gov/mosaic/Lunar_Clementine_UVVIS_750nm_Global_Mosaic_118m_v2.1.tif"
    Write-Host ""
    Write-Host "Or use curl (if available):"
    Write-Host "curl -L -o `"$moonFile`" `"$moonUrl`""
}

Write-Host ""
Write-Host ""

# Download FeO
Write-Host "=========================================="
Write-Host "Downloading feo.tif..."
Write-Host "=========================================="
$feoUrl = "https://planetarymaps.usgs.gov/mosaic/Lunar_Clementine_UVVIS_FeO_ClrBinned_70S70N_1km.tif"
$feoFile = "$dataDir\feo.tif"

try {
    Write-Host "Downloading feo.tif..."
    $ProgressPreference = 'SilentlyContinue'
    $webClient = New-Object System.Net.WebClient
    $webClient.DownloadFile($feoUrl, $feoFile)
    $webClient.Dispose()
    
    Write-Host ""
    Write-Host "✓ feo.tif downloaded successfully!"
    $size = (Get-Item $feoFile).Length / 1MB
    Write-Host "  File size: $([math]::Round($size, 2)) MB"
} catch {
    Write-Host ""
    Write-Host "✗ Failed to download feo.tif: $_"
    Write-Host ""
    Write-Host "Download manually from:"
    Write-Host "https://planetarymaps.usgs.gov/mosaic/Lunar_Clementine_UVVIS_FeO_ClrBinned_70S70N_1km.tif"
}

Write-Host ""
Write-Host "=========================================="
Write-Host "Download complete!"
Write-Host "=========================================="
Write-Host ""
Write-Host "Note: If downloads fail, you can:"
Write-Host "1. Use a download manager (like wget with resume capability)"
Write-Host "2. Download manually from the USGS website"
Write-Host "3. Use the Map-a-Planet tool: https://astrogeology.usgs.gov/search/map/moon_clementine_uvvis_global_mosaic_118m"

