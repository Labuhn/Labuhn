# InstaAdBlocker (iOS)

Safari-Erweiterung + Begleit-App, die **gesponserte Beiträge und Reels auf instagram.com** ausblendet.

> **Wichtig:** iOS erlaubt keiner App, Werbung *in der offiziellen Instagram-App* zu blockieren
> (Apps laufen isoliert, und Instagram lädt Werbung über dieselben Server wie normale Posts –
> DNS-/VPN-Blocker helfen daher auch nicht). Der Blocker wirkt, wenn du Instagram **in Safari** nutzt.
> Tipp: instagram.com in Safari öffnen → Teilen → „Zum Home-Bildschirm“ – dann fühlt es sich wie eine App an.

## Aufbau
| Pfad | Inhalt |
|---|---|
| `App/` | SwiftUI-App mit Aktivierungsanleitung |
| `Extension/SafariWebExtensionHandler.swift` | Erweiterungs-Einstiegspunkt |
| `Extension/Resources/content.js` | Erkennt „Gesponsert“/„Sponsored“ (30+ Sprachen) und versteckt den Beitrag, auch bei nachgeladenen Posts |
| `project.yml` | XcodeGen-Projektdefinition |

## Installieren

### Variante A – mit Mac
```bash
brew install xcodegen
cd InstaAdBlocker && xcodegen generate
open InstaAdBlocker.xcodeproj
```
In Xcode bei beiden Targets unter *Signing & Capabilities* dein Team (kostenlose Apple-ID reicht) wählen,
iPhone anschließen, ▶ drücken.

### Variante B – nur Windows
1. Auf GitHub: *Actions* → **InstaAdBlocker IPA bauen** → *Run workflow*.
2. Artefakt `InstaAdBlocker-unsigned-ipa` herunterladen und entpacken.
3. Mit [Sideloadly](https://sideloadly.io) (Windows) und deiner Apple-ID aufs iPhone installieren.
   Bei kostenloser Apple-ID muss die App alle 7 Tage neu signiert werden.
4. Auf dem iPhone: *Einstellungen → Allgemein → VPN & Geräteverwaltung* → Entwickler vertrauen.

## Aktivieren
*Einstellungen → Apps → Safari → Erweiterungen → InstaAdBlocker* einschalten und für
`instagram.com` auf **Erlauben** stellen.

## Wenn Werbung wieder durchrutscht
Instagram ändert sein Layout gelegentlich. Fehlt ein Sprach-Label, in `content.js` zu
`SPONSORED_LABELS` hinzufügen.
