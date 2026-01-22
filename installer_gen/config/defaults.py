def default_config_text() -> str:
    return """app:
  name: ExampleApp
  version: "1.0.0"
  publisher: "Example Publisher"
  install_dir: "$PROGRAMFILES\\\\ExampleApp"
  output_name: "ExampleApp_Setup"

files:
  - source: "app"
    target: "$INSTDIR"

shortcuts:
  start_menu: true
  desktop: true
"""
