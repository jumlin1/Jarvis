use serde::Serialize;

#[derive(Serialize)]
struct SystemStats {
    cpu: f32,
    memory: f32,
}

#[tauri::command]
fn get_system_stats() -> SystemStats {
    use std::process::Command;

    let mut cpu = 0.0;
    let mut memory = 0.0;

    // Get CPU usage on Windows via WMIC
    if cfg!(target_os = "windows") {
        if let Ok(output) = Command::new("wmic")
            .args(&["cpu", "get", "loadpercentage"])
            .output()
        {
            if let Ok(text) = String::from_utf8(output.stdout) {
                for line in text.lines() {
                    if let Ok(val) = line.trim().parse::<f32>() {
                        cpu = val;
                        break;
                    }
                }
            }
        }

        // Get Memory usage via WMIC
        if let Ok(output) = Command::new("wmic")
            .args(&["OS", "get", "FreePhysicalMemory,TotalVisibleMemorySize", "/Value"])
            .output()
        {
            if let Ok(text) = String::from_utf8(output.stdout) {
                let mut total = 0u64;
                let mut free = 0u64;

                for line in text.lines() {
                    if line.starts_with("TotalVisibleMemorySize=") {
                        if let Ok(val) = line.split('=').nth(1).unwrap_or("0").parse::<u64>() {
                            total = val;
                        }
                    } else if line.starts_with("FreePhysicalMemory=") {
                        if let Ok(val) = line.split('=').nth(1).unwrap_or("0").parse::<u64>() {
                            free = val;
                        }
                    }
                }

                if total > 0 {
                    memory = ((total - free) as f32 / total as f32) * 100.0;
                }
            }
        }
    }

    SystemStats { cpu, memory }
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
  tauri::Builder::default()
    .setup(|app| {
      if cfg!(debug_assertions) {
        app.handle().plugin(
          tauri_plugin_log::Builder::default()
            .level(log::LevelFilter::Info)
            .build(),
        )?;
      }
      Ok(())
    })
    .invoke_handler(tauri::generate_handler![get_system_stats])
    .run(tauri::generate_context!())
    .expect("error while running tauri application");
}
