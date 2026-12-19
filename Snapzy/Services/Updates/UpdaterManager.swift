import AppKit

/// Pinny distributes releases manually. Never install updates from the upstream appcast.
@MainActor
final class UpdaterManager {
  static let shared = UpdaterManager()
  static let latestRelease = URL(string: "https://github.com/realruian/Pinny/releases/latest")!

  func checkForUpdates() {
    NSWorkspace.shared.open(Self.latestRelease)
  }
}
