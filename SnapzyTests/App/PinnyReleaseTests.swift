import AppKit
import XCTest
@testable import Snapzy

@MainActor
final class PinnyReleaseTests: XCTestCase {
  func testPublicIdentityAndUpdateTarget() {
    let identifier = "io.github.realruian.Pinny"
    XCTAssertTrue(AppBundleIdentity.matches(identifier, debugBuild: false))
    XCTAssertFalse(AppBundleIdentity.matches(identifier + ".other", debugBuild: false))
    let home = URL(fileURLWithPath: "/Users/example", isDirectory: true)
    let config = SnapzyConfigurationPaths.suggestedConfigURL(homeDirectory: home, bundleIdentifier: identifier)
    XCTAssertEqual(config.path, "/Users/example/.config/pinny/config.toml")
    XCTAssertEqual(UpdaterManager.latestRelease.absoluteString, "https://github.com/realruian/Pinny/releases/latest")
  }

  func testRerecordMustProduceANonemptyFile() throws {
    let directory = FileManager.default.temporaryDirectory
    let url = directory.appendingPathComponent(UUID().uuidString + ".mp4")
    defer { try? FileManager.default.removeItem(at: url) }
    XCTAssertFalse(PinnyRecordingController.hasRecordingOutput(directory))
    XCTAssertFalse(PinnyRecordingController.hasRecordingOutput(url))
    try Data().write(to: url)
    XCTAssertFalse(PinnyRecordingController.hasRecordingOutput(url))
    try Data([1, 2, 3]).write(to: url)
    XCTAssertTrue(PinnyRecordingController.hasRecordingOutput(url))
  }

  func testFailedMediaCopyPreservesPasteboard() throws {
    let board = NSPasteboard.withUniqueName()
    defer { board.releaseGlobally() }
    let url = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString + " 中文.mp4")
    defer { try? FileManager.default.removeItem(at: url) }
    XCTAssertTrue(board.setString("previous", forType: .string))
    XCTAssertFalse(ClipboardHelper.copyMediaFile(from: url, to: board))
    XCTAssertEqual(board.string(forType: .string), "previous")
    try Data([1]).write(to: url)
    XCTAssertTrue(ClipboardHelper.copyMediaFile(from: url, to: board))
    XCTAssertEqual(board.string(forType: .string), url.path)
  }

  func testInvalidPlaybackTimesNeverTrap() {
    for value in [Double.nan, .infinity, -.infinity, .greatestFiniteMagnitude, -1] {
      XCTAssertEqual(PinnyRecordingPlaybackBar.time(value), "0:00")
    }
    XCTAssertEqual(PinnyRecordingPlaybackBar.time(3600.9), "60:00")
  }

  func testWebPExport() throws {
    let pixels = try XCTUnwrap(TestImageFactory.solidColor(width: 80, height: 60))
    let data = try XCTUnwrap(WebPEncoderService.encode(pixels))
    XCTAssertEqual(String(data: data[8..<12], encoding: .ascii), "WEBP")
    XCTAssertEqual(NSImage(data: data)?.size, CGSize(width: 80, height: 60))
  }
}
