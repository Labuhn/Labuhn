import SwiftUI

@main
struct InstaAdBlockerApp: App {
    var body: some Scene {
        WindowGroup {
            ContentView()
        }
    }
}

struct ContentView: View {
    var body: some View {
        NavigationStack {
            List {
                Section {
                    Label("Blendet gesponserte Beiträge und Reels auf instagram.com in Safari aus.",
                          systemImage: "eye.slash")
                }
                Section("So aktivierst du den Blocker") {
                    Step(n: 1, text: "Öffne die Einstellungen-App.")
                    Step(n: 2, text: "Apps → Safari → Erweiterungen")
                    Step(n: 3, text: "„InstaAdBlocker“ antippen und einschalten.")
                    Step(n: 4, text: "Bei „instagram.com“ auf „Erlauben“ stellen.")
                    Step(n: 5, text: "Instagram in Safari öffnen: instagram.com")
                }
                Section {
                    Button("Einstellungen öffnen") {
                        if let url = URL(string: UIApplication.openSettingsURLString) {
                            UIApplication.shared.open(url)
                        }
                    }
                    Link("instagram.com in Safari öffnen",
                         destination: URL(string: "https://www.instagram.com/")!)
                }
                Section("Wichtig") {
                    Text("Apple erlaubt keiner App, Werbung in der offiziellen Instagram-App zu blockieren. Der Blocker wirkt deshalb nur, wenn du Instagram in Safari benutzt.")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }
            }
            .navigationTitle("InstaAdBlocker")
        }
    }
}

private struct Step: View {
    let n: Int
    let text: String
    var body: some View {
        HStack(alignment: .top, spacing: 12) {
            Text("\(n)")
                .font(.headline)
                .frame(width: 28, height: 28)
                .background(Circle().fill(Color.accentColor.opacity(0.15)))
            Text(text)
        }
    }
}
