<#
.SYNOPSIS
PowerShell runner for standalone skill repository sec-llm-prompt-injection-defense.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/sec-llm-prompt-injection-defense'
)

$ErrorActionPreference = 'Stop'
$SkillId = '163'
$SkillSlug = 'sec-llm-prompt-injection-defense'
$RepoUrl = 'https://github.com/vbc-official/sec-llm-prompt-injection-defense.git'

$RequiredInputs = @(
    @{ Field = 'Agent Architecture & Tools'; Detail = 'List of LLM tools/functions, APIs, and whether they read or mutate state.' },
    @{ Field = 'Untrusted Data Sources'; Detail = 'RAG document sources, user inputs, web scrapers, or third-party webhooks.' },
    @{ Field = 'Sensitive Assets'; Detail = 'Confidential data, PII, system prompts, or external side effects (emails, payments, writes).' },
    @{ Field = 'User & Tenant Model'; Detail = 'How user permissions map to retrieved documents and allowed tool actions.' }
)
$Checklist = @(
    'Tool-permission matrix classifying tools as Read-Only, Scoped-Write, or Human-Approved.',
    'Tenant-filtered RAG retrieval pipeline with ingestion sanitization.',
    'Markdown/output sanitizer blocking external image/URL exfiltration.',
    'Adversarial prompt-injection test suite integrated into CI.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Defending AI Agents and RAG Pipelines Against Prompt Injection'
            Category = 'Cybersecurity & AppSec'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
