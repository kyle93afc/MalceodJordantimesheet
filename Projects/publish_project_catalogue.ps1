param(
    [string]$CsvPath,
    [string]$CataloguePath = (Join-Path $PSScriptRoot 'project_aliases.json')
)

$ErrorActionPreference = 'Stop'

try {
    if (-not $CsvPath) {
        $latest = Get-ChildItem -LiteralPath (Join-Path $env:USERPROFILE 'Downloads') -Filter 'Export_*.csv' -File |
            Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if (-not $latest) { throw 'No Export_*.csv found in Downloads. Drag your CMAP CSV onto Update projects.bat.' }
        $CsvPath = $latest.FullName
    }

    $rows = @(Import-Csv -LiteralPath $CsvPath -Encoding UTF8)
    if ($rows.Count -eq 0 -or 'Project No - Title' -notin $rows[0].PSObject.Properties.Name) {
        throw "The CSV must contain rows and a 'Project No - Title' column."
    }
    $incoming = [ordered]@{}
    foreach ($row in $rows) {
        $title = [string]$row.'Project No - Title'
        if ($title -notmatch '^\s*(.+?)\s+-\s+(.+?)\s*$') {
            throw "Invalid project number and title: $title. The existing catalogue was not changed."
        }
        $key = $Matches[1].Trim() + '-'
        $description = $Matches[2].Trim()
        if ($incoming.Contains($key) -and $incoming[$key] -ne $description) {
            throw "Conflicting descriptions for $key. The existing catalogue was not changed."
        }
        $incoming[$key] = $description
    }

    $aliases = [ordered]@{}
    if (Test-Path -LiteralPath $CataloguePath) {
        $existing = Get-Content -Raw -LiteralPath $CataloguePath -Encoding UTF8 | ConvertFrom-Json
        if ($existing -isnot [pscustomobject]) { throw 'The existing catalogue is not a JSON object.' }
        foreach ($property in $existing.PSObject.Properties) {
            if (-not $property.Name.EndsWith('-') -or $property.Name.Length -lt 2 -or
                $property.Value -isnot [string] -or -not $property.Value.Trim()) {
                throw 'The existing catalogue contains an invalid project description.'
            }
            $aliases[$property.Name] = $property.Value
        }
    }
    foreach ($key in $incoming.Keys) { $aliases[$key] = $incoming[$key] }

    $directory = Split-Path -Parent $CataloguePath
    [System.IO.Directory]::CreateDirectory($directory) | Out-Null
    $temporary = Join-Path $directory ([guid]::NewGuid().ToString() + '.tmp')
    try {
        [System.IO.File]::WriteAllText($temporary, ($aliases | ConvertTo-Json -Depth 3), [System.Text.UTF8Encoding]::new($false))
        if (Test-Path -LiteralPath $CataloguePath) {
            $backups = Join-Path $directory 'Backups'
            [System.IO.Directory]::CreateDirectory($backups) | Out-Null
            $backup = Join-Path $backups ('project_aliases_' + (Get-Date -Format 'yyyyMMdd_HHmmss_fff') + '.json')
            $deadline = [DateTime]::UtcNow.AddSeconds(10)
            while ($true) {
                try {
                    [System.IO.File]::Replace($temporary, $CataloguePath, $backup)
                    break
                } catch {
                    $errorCode = $_.Exception.GetBaseException().HResult -band 0xFFFF
                    if ($errorCode -notin 32, 33) { throw }
                    if ([DateTime]::UtcNow -ge $deadline) {
                        throw 'The project catalogue is still in use. Close any editor or preview displaying it, then try again. The previous catalogue has been kept.'
                    }
                    Start-Sleep -Milliseconds 500
                }
            }
        } else {
            [System.IO.File]::Move($temporary, $CataloguePath)
        }
    } finally {
        if (Test-Path -LiteralPath $temporary) { Remove-Item -LiteralPath $temporary }
    }
    Write-Host "Published $($incoming.Count) project descriptions from $CsvPath"
    Write-Host "Catalogue contains $($aliases.Count) projects. Historical descriptions were kept."
    Write-Host 'Updated apps refresh within five minutes while W: is available.'
} catch {
    Write-Error $_
    exit 1
}
