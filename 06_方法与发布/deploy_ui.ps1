# 星火次世代交互课件 · 阿里云部署面板
# 仅使用 Windows 自带 WPF + OpenSSH，无第三方依赖。
param()

$ErrorActionPreference = 'Stop'
$BaseDir = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }
$DeployScript = Join-Path $BaseDir 'deploy_aliyun.sh'
$ConsoleBat = Join-Path $BaseDir '云端部署-命令行.bat'
$WorkDir = Join-Path $env:LOCALAPPDATA 'StarSpark'
$OutLog = Join-Path $WorkDir 'deploy.out.log'
$ErrLog = Join-Path $WorkDir 'deploy.err.log'
$KnownHosts = Join-Path $WorkDir 'known_hosts'
$AskPass = Join-Path $WorkDir 'askpass.exe'

New-Item -ItemType Directory -Force -Path $WorkDir | Out-Null

try {
    Add-Type -AssemblyName PresentationFramework
    Add-Type -AssemblyName PresentationCore
    Add-Type -AssemblyName WindowsBase
} catch {
    [System.Windows.MessageBox]::Show("无法加载 WPF：$($_.Exception.Message)", '星火云端部署')
    exit 1
}

$xaml = @'
<Window xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
        xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
        Title="星火 · 云端部署" Width="900" Height="900"
        WindowStartupLocation="CenterScreen" WindowStyle="None"
        AllowsTransparency="True" Background="Transparent"
        ResizeMode="NoResize" ShowInTaskbar="True">
  <Window.Resources>
    <SolidColorBrush x:Key="Bg" Color="#0A0F1C"/>
    <SolidColorBrush x:Key="Panel" Color="#111827"/>
    <SolidColorBrush x:Key="Panel2" Color="#0D1626"/>
    <SolidColorBrush x:Key="Line" Color="#26324A"/>
    <SolidColorBrush x:Key="Gold" Color="#D8B26A"/>
    <SolidColorBrush x:Key="GoldHi" Color="#E9C98B"/>
    <SolidColorBrush x:Key="Text" Color="#E9E3D5"/>
    <SolidColorBrush x:Key="Muted" Color="#8E99AD"/>

    <Style x:Key="FieldLabel" TargetType="TextBlock">
      <Setter Property="Foreground" Value="{StaticResource Muted}"/>
      <Setter Property="FontSize" Value="12"/>
      <Setter Property="FontFamily" Value="Microsoft YaHei UI"/>
      <Setter Property="Margin" Value="0,0,0,6"/>
    </Style>

    <Style x:Key="Field" TargetType="TextBox">
      <Setter Property="Background" Value="#0B1424"/>
      <Setter Property="Foreground" Value="{StaticResource Text}"/>
      <Setter Property="BorderBrush" Value="{StaticResource Line}"/>
      <Setter Property="BorderThickness" Value="1"/>
      <Setter Property="Padding" Value="12,9"/>
      <Setter Property="FontSize" Value="14"/>
      <Setter Property="FontFamily" Value="Microsoft YaHei UI"/>
      <Setter Property="CaretBrush" Value="{StaticResource Gold}"/>
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="TextBox">
            <Border x:Name="FieldBorder" Background="{TemplateBinding Background}"
                    BorderBrush="{TemplateBinding BorderBrush}"
                    BorderThickness="{TemplateBinding BorderThickness}"
                    CornerRadius="8">
              <ScrollViewer x:Name="PART_ContentHost" Margin="{TemplateBinding Padding}"/>
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsKeyboardFocused" Value="True">
                <Setter TargetName="FieldBorder" Property="BorderBrush" Value="{StaticResource Gold}"/>
              </Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>

    <Style x:Key="PasswordField" TargetType="PasswordBox">
      <Setter Property="Background" Value="#0B1424"/>
      <Setter Property="Foreground" Value="{StaticResource Text}"/>
      <Setter Property="BorderBrush" Value="{StaticResource Line}"/>
      <Setter Property="BorderThickness" Value="1"/>
      <Setter Property="Padding" Value="12,9"/>
      <Setter Property="FontSize" Value="14"/>
      <Setter Property="FontFamily" Value="Microsoft YaHei UI"/>
      <Setter Property="CaretBrush" Value="{StaticResource Gold}"/>
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="PasswordBox">
            <Border x:Name="FieldBorder" Background="{TemplateBinding Background}"
                    BorderBrush="{TemplateBinding BorderBrush}"
                    BorderThickness="{TemplateBinding BorderThickness}"
                    CornerRadius="8">
              <ScrollViewer x:Name="PART_ContentHost" Margin="{TemplateBinding Padding}"/>
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsKeyboardFocused" Value="True">
                <Setter TargetName="FieldBorder" Property="BorderBrush" Value="{StaticResource Gold}"/>
              </Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>

    <Style x:Key="GoldButton" TargetType="Button">
      <Setter Property="Background" Value="{StaticResource Gold}"/>
      <Setter Property="Foreground" Value="#0A0F1C"/>
      <Setter Property="FontSize" Value="14"/>
      <Setter Property="FontWeight" Value="SemiBold"/>
      <Setter Property="FontFamily" Value="Microsoft YaHei UI"/>
      <Setter Property="Padding" Value="20,10"/>
      <Setter Property="BorderThickness" Value="0"/>
      <Setter Property="Cursor" Value="Hand"/>
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="Button">
            <Border x:Name="ButtonBorder" Background="{TemplateBinding Background}"
                    CornerRadius="9" Padding="{TemplateBinding Padding}">
              <ContentPresenter HorizontalAlignment="Center" VerticalAlignment="Center"/>
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsMouseOver" Value="True">
                <Setter TargetName="ButtonBorder" Property="Background" Value="{StaticResource GoldHi}"/>
              </Trigger>
              <Trigger Property="IsPressed" Value="True">
                <Setter TargetName="ButtonBorder" Property="Background" Value="#B8924E"/>
              </Trigger>
              <Trigger Property="IsEnabled" Value="False">
                <Setter TargetName="ButtonBorder" Property="Opacity" Value="0.4"/>
              </Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>

    <Style x:Key="GhostButton" TargetType="Button">
      <Setter Property="Background" Value="Transparent"/>
      <Setter Property="Foreground" Value="#C9D3E3"/>
      <Setter Property="BorderBrush" Value="#3A4665"/>
      <Setter Property="BorderThickness" Value="1"/>
      <Setter Property="FontSize" Value="13"/>
      <Setter Property="FontFamily" Value="Microsoft YaHei UI"/>
      <Setter Property="Padding" Value="14,9"/>
      <Setter Property="Cursor" Value="Hand"/>
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="Button">
            <Border x:Name="ButtonBorder" Background="{TemplateBinding Background}"
                    BorderBrush="{TemplateBinding BorderBrush}"
                    BorderThickness="{TemplateBinding BorderThickness}"
                    CornerRadius="9" Padding="{TemplateBinding Padding}">
              <ContentPresenter HorizontalAlignment="Center" VerticalAlignment="Center"/>
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsMouseOver" Value="True">
                <Setter TargetName="ButtonBorder" Property="Background" Value="#182238"/>
                <Setter TargetName="ButtonBorder" Property="BorderBrush" Value="{StaticResource Gold}"/>
              </Trigger>
              <Trigger Property="IsEnabled" Value="False">
                <Setter TargetName="ButtonBorder" Property="Opacity" Value="0.35"/>
              </Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>

    <Style x:Key="ChromeButton" TargetType="Button">
      <Setter Property="Background" Value="Transparent"/>
      <Setter Property="Foreground" Value="#8E99AD"/>
      <Setter Property="FontSize" Value="16"/>
      <Setter Property="Width" Value="36"/>
      <Setter Property="Height" Value="32"/>
      <Setter Property="BorderThickness" Value="0"/>
      <Setter Property="Cursor" Value="Hand"/>
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="Button">
            <Border x:Name="ButtonBorder" Background="{TemplateBinding Background}" CornerRadius="7">
              <ContentPresenter HorizontalAlignment="Center" VerticalAlignment="Center"/>
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsMouseOver" Value="True">
                <Setter TargetName="ButtonBorder" Property="Background" Value="#1B2740"/>
                <Setter Property="Foreground" Value="#E9E3D5"/>
              </Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>

    <Style TargetType="{x:Type ScrollBar}">
      <Setter Property="Background" Value="#0B1424"/>
      <Setter Property="Width" Value="9"/>
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="{x:Type ScrollBar}">
            <Grid Background="{TemplateBinding Background}">
              <Track x:Name="PART_Track" IsDirectionReversed="True">
                <Track.DecreaseRepeatButton>
                  <RepeatButton Command="ScrollBar.PageUpCommand" Opacity="0"/>
                </Track.DecreaseRepeatButton>
                <Track.Thumb>
                  <Thumb>
                    <Thumb.Template>
                      <ControlTemplate TargetType="{x:Type Thumb}">
                        <Border Background="#3A4665" CornerRadius="4" Margin="1"/>
                      </ControlTemplate>
                    </Thumb.Template>
                  </Thumb>
                </Track.Thumb>
                <Track.IncreaseRepeatButton>
                  <RepeatButton Command="ScrollBar.PageDownCommand" Opacity="0"/>
                </Track.IncreaseRepeatButton>
              </Track>
            </Grid>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>
  </Window.Resources>

  <Border x:Name="Shell" Margin="18" Background="{StaticResource Bg}"
          CornerRadius="18" BorderBrush="{StaticResource Line}" BorderThickness="1">
    <Border.Effect>
      <DropShadowEffect Color="#000000" BlurRadius="30" ShadowDepth="8" Opacity="0.55"/>
    </Border.Effect>
    <Grid>
      <Grid.RowDefinitions>
        <RowDefinition Height="56"/>
        <RowDefinition Height="*"/>
        <RowDefinition Height="Auto"/>
      </Grid.RowDefinitions>

      <Grid x:Name="TopBar" Grid.Row="0" Background="#0C1322">
        <TextBlock x:Name="DragTitle" Text="✦  STARSPARK   /   云端部署"
                   Foreground="#CBB98F" FontSize="12" FontFamily="Consolas"
                   VerticalAlignment="Center" Margin="24,0,0,0"/>
        <StackPanel Orientation="Horizontal" HorizontalAlignment="Right" Margin="0,0,12,0">
          <Button x:Name="MinBtn" Content="—" Style="{StaticResource ChromeButton}"/>
          <Button x:Name="CloseBtn" Content="×" Style="{StaticResource ChromeButton}"/>
        </StackPanel>
      </Grid>

      <ScrollViewer Grid.Row="1" VerticalScrollBarVisibility="Auto" HorizontalScrollBarVisibility="Disabled">
        <StackPanel Margin="30,22,30,18">
          <TextBlock Text="星 火" FontFamily="KaiTi" FontSize="34" Foreground="{StaticResource Gold}"
                     FontWeight="Bold" Margin="0,0,0,2"/>
          <TextBlock Text="次世代交互课件 · 阿里云部署" FontFamily="Microsoft YaHei UI" FontSize="15"
                     Foreground="{StaticResource Text}" Margin="0,0,0,4"/>
          <TextBlock Text="把 studio 放到云服务器上，关掉电脑也能打开课件生成器。"
                     FontFamily="Microsoft YaHei UI" FontSize="12.5" Foreground="{StaticResource Muted}"
                     Margin="0,0,0,20"/>

          <Border Background="{StaticResource Panel}" BorderBrush="{StaticResource Line}" BorderThickness="1"
                  CornerRadius="12" Padding="18">
            <StackPanel>
              <TextBlock Text="服务器" FontFamily="Microsoft YaHei UI" FontSize="13" FontWeight="SemiBold"
                         Foreground="{StaticResource Gold}" Margin="0,0,0,14"/>
              <Grid>
                <Grid.ColumnDefinitions>
                  <ColumnDefinition Width="2*"/>
                  <ColumnDefinition Width="1.2*"/>
                  <ColumnDefinition Width="0.8*"/>
                </Grid.ColumnDefinitions>
                <Grid.RowDefinitions>
                  <RowDefinition Height="Auto"/>
                  <RowDefinition Height="Auto"/>
                  <RowDefinition Height="Auto"/>
                  <RowDefinition Height="Auto"/>
                </Grid.RowDefinitions>

                <TextBlock Grid.Row="0" Grid.Column="0" Text="服务器公网 IP" Style="{StaticResource FieldLabel}"/>
                <TextBlock Grid.Row="0" Grid.Column="1" Text="SSH 用户" Style="{StaticResource FieldLabel}" Margin="14,0,0,6"/>
                <TextBlock Grid.Row="0" Grid.Column="2" Text="端口" Style="{StaticResource FieldLabel}" Margin="14,0,0,6"/>

                <TextBox x:Name="IpBox" Grid.Row="1" Grid.Column="0" Text="8.137.60.56" Style="{StaticResource Field}"/>
                <TextBox x:Name="UserBox" Grid.Row="1" Grid.Column="1" Text="root" Style="{StaticResource Field}" Margin="14,0,0,0"/>
                <TextBox x:Name="PortBox" Grid.Row="1" Grid.Column="2" Text="22" Style="{StaticResource Field}" Margin="14,0,0,0"/>

                <TextBlock Grid.Row="2" Grid.Column="0" Text="SSH 密码" Style="{StaticResource FieldLabel}" Margin="0,16,0,6"/>
                <PasswordBox x:Name="PassBox" Grid.Row="3" Grid.Column="0" Grid.ColumnSpan="2" Style="{StaticResource PasswordField}"/>
                <TextBlock Grid.Row="3" Grid.Column="2" Text="仅本机内存使用" FontFamily="Microsoft YaHei UI"
                           FontSize="11" Foreground="{StaticResource Muted}" VerticalAlignment="Center"
                           HorizontalAlignment="Right" Margin="12,0,0,0"/>
              </Grid>
              <TextBlock Text="已有 SSH key 时密码可留空；首次连接会自动记录服务器指纹。"
                         FontFamily="Microsoft YaHei UI" FontSize="11.5" Foreground="{StaticResource Muted}"
                         Margin="0,12,0,0"/>
            </StackPanel>
          </Border>

          <Grid Margin="0,18,0,0">
            <StackPanel Orientation="Horizontal" VerticalAlignment="Center">
              <Border x:Name="StatusPill" Background="#182238" CornerRadius="12" Padding="12,6">
                <TextBlock x:Name="StatusText" Text="待部署" Foreground="{StaticResource Muted}"
                           FontFamily="Microsoft YaHei UI" FontSize="12" FontWeight="SemiBold"/>
              </Border>
              <TextBlock x:Name="StatusDetail" Text="等待连接" Foreground="{StaticResource Muted}"
                         FontFamily="Microsoft YaHei UI" FontSize="12" VerticalAlignment="Center"
                         Margin="12,0,0,0"/>
            </StackPanel>
            <ProgressBar x:Name="Progress" Width="220" Height="4" HorizontalAlignment="Right"
                         VerticalAlignment="Center" Background="#182238" Foreground="{StaticResource Gold}"
                         BorderThickness="0" IsIndeterminate="False" Value="0"/>
          </Grid>

          <Border Background="{StaticResource Panel2}" BorderBrush="{StaticResource Line}" BorderThickness="1"
                  CornerRadius="12" Margin="0,16,0,0" Padding="14">
            <Grid>
              <Grid.RowDefinitions>
                <RowDefinition Height="Auto"/>
                <RowDefinition Height="*"/>
              </Grid.RowDefinitions>
              <TextBlock Text="运行日志" FontFamily="Microsoft YaHei UI" FontSize="12" FontWeight="SemiBold"
                         Foreground="{StaticResource Gold}" Margin="2,0,0,10"/>
              <TextBox x:Name="LogBox" Grid.Row="1" Height="210" IsReadOnly="True" AcceptsReturn="True"
                       VerticalScrollBarVisibility="Auto" HorizontalScrollBarVisibility="Disabled"
                       Background="#070B12" Foreground="#B7C3D6" BorderBrush="#1E2940" BorderThickness="1"
                       FontFamily="Consolas" FontSize="12" Padding="10" TextWrapping="Wrap"/>
            </Grid>
          </Border>
        </StackPanel>
      </ScrollViewer>

      <Border Grid.Row="2" Background="#0C1322" CornerRadius="0,0,18,18" Padding="30,14">
        <Grid>
          <TextBlock x:Name="FooterHint" Text="首次部署约 5–10 分钟，构建镜像时会下载 Chromium 与中文字体。"
                     FontFamily="Microsoft YaHei UI" FontSize="11.5" Foreground="{StaticResource Muted}"
                     VerticalAlignment="Center"/>
          <StackPanel Orientation="Horizontal" HorizontalAlignment="Right">
            <Button x:Name="ConsoleBtn" Content="命令行模式" Style="{StaticResource GhostButton}" Margin="0,0,10,0"/>
            <Button x:Name="OpenBtn" Content="打开后台" Style="{StaticResource GhostButton}" Margin="0,0,10,0" Visibility="Collapsed"/>
            <Button x:Name="StopBtn" Content="停止" Style="{StaticResource GhostButton}" Margin="0,0,10,0" IsEnabled="False"/>
            <Button x:Name="DeployBtn" Content="开始部署" Style="{StaticResource GoldButton}"/>
          </StackPanel>
        </Grid>
      </Border>
    </Grid>
  </Border>
</Window>
'@

$reader = New-Object System.Xml.XmlNodeReader ([xml]$xaml)
$window = [Windows.Markup.XamlReader]::Load($reader)
$Shell = $window.FindName('Shell')
$DragTitle = $window.FindName('DragTitle')
$MinBtn = $window.FindName('MinBtn')
$CloseBtn = $window.FindName('CloseBtn')
$IpBox = $window.FindName('IpBox')
$UserBox = $window.FindName('UserBox')
$PortBox = $window.FindName('PortBox')
$PassBox = $window.FindName('PassBox')
$StatusPill = $window.FindName('StatusPill')
$StatusText = $window.FindName('StatusText')
$StatusDetail = $window.FindName('StatusDetail')
$Progress = $window.FindName('Progress')
$LogBox = $window.FindName('LogBox')
$DeployBtn = $window.FindName('DeployBtn')
$StopBtn = $window.FindName('StopBtn')
$ConsoleBtn = $window.FindName('ConsoleBtn')
$OpenBtn = $window.FindName('OpenBtn')
$FooterHint = $window.FindName('FooterHint')

$script:proc = $null
$script:timer = $null
$script:outOffset = 0
$script:errOffset = 0
$script:finishing = $false
$script:entryUrl = $null
$script:brushConverter = New-Object System.Windows.Media.BrushConverter
$script:sshexe = Join-Path $env:SystemRoot 'System32\OpenSSH\ssh.exe'

function Set-Brush([string]$color) {
    return $script:brushConverter.ConvertFromString($color)
}

function Add-Log([string]$text) {
    if ([string]::IsNullOrEmpty($text)) { return }
    $LogBox.AppendText($text)
    $LogBox.ScrollToEnd()
}

function Set-Status([string]$text, [string]$color, [string]$detail) {
    $StatusText.Text = $text
    $StatusText.Foreground = Set-Brush $color
    if ($detail) { $StatusDetail.Text = $detail }
    $StatusPill.Background = Set-Brush '#182238'
}

function Set-Busy([bool]$busy) {
    $DeployBtn.IsEnabled = -not $busy
    $StopBtn.IsEnabled = $busy
    $Progress.IsIndeterminate = $busy
    if (-not $busy) { $Progress.Value = 0 }
}

function Ensure-AskPass {
    if (Test-Path -LiteralPath $AskPass) { return $AskPass }
    $cs = Join-Path $WorkDir 'askpass.cs'
    $build = Join-Path $WorkDir 'build_askpass.ps1'
    $source = @'
using System;
class SparkAskPass {
    static void Main() {
        Console.Out.Write(Environment.GetEnvironmentVariable("SPARK_SSH_PASSWORD") ?? "");
    }
}
'@
    [IO.File]::WriteAllText($cs, $source, [Text.UTF8Encoding]::new($false))
    $cmd = "Add-Type -OutputType ConsoleApplication -OutputAssembly '$AskPass' -TypeDefinition (Get-Content -Raw '$cs')"
    [IO.File]::WriteAllText($build, $cmd, [Text.UTF8Encoding]::new($false))
    $ps = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
    $p = Start-Process -FilePath $ps -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', $build) -WindowStyle Hidden -Wait -PassThru
    if ($p.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $AskPass)) {
        throw '无法生成 SSH 密码辅助程序，请改用命令行模式。'
    }
    return $AskPass
}

function Read-New([string]$path, [string]$kind) {
    if (-not (Test-Path -LiteralPath $path)) { return }
    try {
        $fs = [IO.File]::Open($path, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite)
        try {
            $sr = New-Object IO.StreamReader($fs, [Text.Encoding]::UTF8)
            $text = $sr.ReadToEnd()
        } finally {
            if ($sr) { $sr.Dispose() }
            $fs.Dispose()
        }
    } catch {
        return
    }
    $offset = if ($kind -eq 'out') { $script:outOffset } else { $script:errOffset }
    if ($text.Length -gt $offset) {
        Add-Log $text.Substring($offset)
        if ($kind -eq 'out') { $script:outOffset = $text.Length } else { $script:errOffset = $text.Length }
    }
}

function Complete-Deploy {
    if ($script:finishing) { return }
    $script:finishing = $true
    if ($script:timer) { $script:timer.Stop() }
    Read-New $OutLog 'out'
    Read-New $ErrLog 'err'
    $code = $null
    if ($script:proc) {
        try {
            $script:proc.WaitForExit()
            $code = $script:proc.ExitCode
        } catch {
            $code = $null
        }
    }
    Set-Busy $false

    $looksDone = $LogBox.Text -match '部署完成。'
    if ($code -eq 0 -or ($null -eq $code -and $looksDone)) {
        Set-Status '部署完成' '#7ED7A1' '服务已启动'
        Add-Log "`r`n[完成] 云服务器部署脚本执行完毕。`r`n"
        $match = [regex]::Match($LogBox.Text, 'https?://[^\s\r\n]+')
        if ($match.Success) {
            $script:entryUrl = $match.Value
            if ($script:deployIp -and $script:entryUrl -match '<ECS公网IP>') {
                $script:entryUrl = $script:entryUrl.Replace('<ECS公网IP>', $script:deployIp)
            }
            $OpenBtn.Visibility = 'Visible'
            $FooterHint.Text = '入口已生成，点右侧「打开后台」即可访问。'
        }
    } else {
        $codeLabel = if ($null -eq $code) { '未知' } else { "$code" }
        Set-Status '部署失败' '#FF7A7A' "退出码 $codeLabel"
        Add-Log "`r`n[失败] 部署没有完成，退出码 $codeLabel。请把上面的报错发给我。`r`n"
        $FooterHint.Text = '可以点「命令行模式」查看完整交互输出。'
    }
}

function Update-Output {
    Read-New $OutLog 'out'
    Read-New $ErrLog 'err'
    if ($script:proc -and $script:proc.HasExited) {
        Complete-Deploy
    }
}

function Start-Deploy {
    if ($script:proc -and -not $script:proc.HasExited) { return }
    $ip = $IpBox.Text.Trim()
    $user = $UserBox.Text.Trim()
    $portText = $PortBox.Text.Trim()
    $password = $PassBox.Password

    if ($ip -notmatch '^\d{1,3}(\.\d{1,3}){3}$') {
        Set-Status '输入有误' '#FFB86B' 'IP 格式不正确'
        return
    }
    foreach ($part in $ip.Split('.')) {
        if ([int]$part -gt 255) {
            Set-Status '输入有误' '#FFB86B' 'IP 段不能大于 255'
            return
        }
    }
    if ($user -notmatch '^[A-Za-z0-9._-]+$') {
        Set-Status '输入有误' '#FFB86B' 'SSH 用户名格式不正确'
        return
    }
    $port = 0
    if (-not [int]::TryParse($portText, [ref]$port) -or $port -lt 1 -or $port -gt 65535) {
        Set-Status '输入有误' '#FFB86B' '端口应为 1–65535'
        return
    }
    if (-not (Test-Path -LiteralPath $DeployScript)) {
        Set-Status '文件缺失' '#FF7A7A' '找不到 deploy_aliyun.sh'
        return
    }
    if (-not (Test-Path -LiteralPath $script:sshexe)) {
        Set-Status '环境缺失' '#FF7A7A' '找不到 Windows OpenSSH'
        return
    }

    $LogBox.Clear()
    $script:outOffset = 0
    $script:errOffset = 0
    $script:finishing = $false
    $script:entryUrl = $null
    $script:deployIp = $ip
    $OpenBtn.Visibility = 'Collapsed'
    $FooterHint.Text = '正在准备连接…'
    Set-Status '连接中' '#D8B26A' "${user}@${ip}:${port}"
    Set-Busy $true

    try {
        $askpass = Ensure-AskPass
    } catch {
        Set-Busy $false
        Set-Status '准备失败' '#FF7A7A' '密码辅助程序不可用'
        Add-Log "[错误] $($_.Exception.Message)`r`n"
        return
    }

    foreach ($path in @($OutLog, $ErrLog)) {
        if (Test-Path -LiteralPath $path) { Remove-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue }
    }

    Add-Log "> 目标：$user@$ip`:$port`r`n"
    Add-Log "> 正在建立 SSH 连接；首次连接会自动接受服务器指纹。`r`n`r`n"

    $oldPassword = $env:SPARK_SSH_PASSWORD
    $oldAskPass = $env:SSH_ASKPASS
    $oldRequire = $env:SSH_ASKPASS_REQUIRE
    $oldDisplay = $env:DISPLAY
    $env:SPARK_SSH_PASSWORD = $password
    $env:SSH_ASKPASS = $askpass
    $env:SSH_ASKPASS_REQUIRE = 'force'
    $env:DISPLAY = ':0'

    $args = @(
        '-p', "$port",
        '-F', 'NUL',
        '-oStrictHostKeyChecking=accept-new',
        "-oUserKnownHostsFile=$KnownHosts",
        '-oPreferredAuthentications=password,keyboard-interactive,publickey',
        '-oNumberOfPasswordPrompts=1',
        '-oConnectTimeout=10',
        '-oServerAliveInterval=30',
        '-oLogLevel=ERROR',
        "$user@$ip",
        'bash', '-s', '--', $ip
    )
    function Quote-Arg([string]$value) {
        if ($value -match '[\s"]') { return '"' + ($value -replace '"', '\"') + '"' }
        return $value
    }
    $argString = ($args | ForEach-Object { Quote-Arg $_ }) -join ' '

    try {
        $script:proc = Start-Process -FilePath $script:sshexe -ArgumentList $argString `
            -RedirectStandardInput $DeployScript -RedirectStandardOutput $OutLog `
            -RedirectStandardError $ErrLog -WindowStyle Hidden -PassThru
    } catch {
        Set-Busy $false
        Set-Status '连接失败' '#FF7A7A' '无法启动 ssh'
        Add-Log "[错误] $($_.Exception.Message)`r`n"
        return
    } finally {
        $env:SPARK_SSH_PASSWORD = $oldPassword
        $env:SSH_ASKPASS = $oldAskPass
        $env:SSH_ASKPASS_REQUIRE = $oldRequire
        $env:DISPLAY = $oldDisplay
    }

    $script:timer = New-Object System.Windows.Threading.DispatcherTimer
    $script:timer.Interval = [TimeSpan]::FromMilliseconds(350)
    $script:timer.Add_Tick({ Update-Output })
    $script:timer.Start()
    Set-Status '部署中' '#D8B26A' '正在执行远程脚本'
    $FooterHint.Text = '部署进行中，请保持窗口打开。'
}

function Stop-Deploy {
    if ($script:proc -and -not $script:proc.HasExited) {
        try { $script:proc.Kill() } catch { }
        if ($script:timer) { $script:timer.Stop() }
        Set-Busy $false
        Set-Status '已停止' '#FFB86B' '进程已终止'
        Add-Log "`r`n[停止] 部署进程已终止。`r`n"
    }
}

$DeployBtn.Add_Click({ Start-Deploy })
$StopBtn.Add_Click({ Stop-Deploy })
$OpenBtn.Add_Click({ if ($script:entryUrl) { Start-Process $script:entryUrl } })
$ConsoleBtn.Add_Click({
    if (Test-Path -LiteralPath $ConsoleBat) {
        Start-Process -FilePath 'cmd.exe' -ArgumentList '/c', "`"$ConsoleBat`"" -WorkingDirectory $BaseDir
    }
})
$MinBtn.Add_Click({ $window.WindowState = 'Minimized' })
$CloseBtn.Add_Click({
    Stop-Deploy
    if ($script:timer) { $script:timer.Stop() }
    $window.Close()
})
$DragTitle.Add_MouseLeftButtonDown({ $window.DragMove() })
$window.Add_Closing({
    if ($script:proc -and -not $script:proc.HasExited) { try { $script:proc.Kill() } catch { } }
})

$window.ShowDialog() | Out-Null

