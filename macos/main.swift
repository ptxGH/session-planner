import AppKit
import WebKit
import UniformTypeIdentifiers

final class PlannerApp: NSObject, NSApplicationDelegate, WKUIDelegate, WKNavigationDelegate {
    private let server = Process()
    private let input = Pipe()
    private let output = Pipe()
    private let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 1220, height: 820),
                                  styleMask: [.titled, .closable, .resizable, .miniaturizable],
                                  backing: .buffered, defer: false)
    private let web = WKWebView()
    private var stopping = false
    private var origin: URL?
    private let russian = Locale.preferredLanguages.first?.hasPrefix("ru") == true

    private func menu(_ title: String, _ items: [(String, String, String)]) {
        let group = NSMenuItem()
        let submenu = NSMenu(title: title)
        for (label, action, key) in items {
            submenu.addItem(withTitle: label, action: NSSelectorFromString(action), keyEquivalent: key)
        }
        group.submenu = submenu
        NSApp.mainMenu?.addItem(group)
    }

    func applicationDidFinishLaunching(_ notification: Notification) {
        NSApp.mainMenu = NSMenu()
        menu("Session Planner", [(russian ? "Завершить Session Planner" : "Quit Session Planner", "terminate:", "q")])
        menu(russian ? "Файл" : "File", [(russian ? "Закрыть" : "Close", "performClose:", "w")])
        menu(russian ? "Правка" : "Edit", [
            (russian ? "Отменить" : "Undo", "undo:", "z"),
            (russian ? "Вырезать" : "Cut", "cut:", "x"),
            (russian ? "Копировать" : "Copy", "copy:", "c"),
            (russian ? "Вставить" : "Paste", "paste:", "v"),
            (russian ? "Выбрать всё" : "Select All", "selectAll:", "a")
        ])
        window.title = "Session Planner"
        window.minSize = NSSize(width: 520, height: 480)
        window.isReleasedWhenClosed = false
        window.center()
        window.setFrameAutosaveName("PlannerWindow")
        web.uiDelegate = self
        web.navigationDelegate = self
        window.contentView = web
        window.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps: true)

        server.executableURL = Bundle.main.resourceURL!.appendingPathComponent("engine/SessionPlanner")
        server.arguments = ["--mac-app"]
        server.standardInput = input
        server.standardOutput = output
        server.terminationHandler = { [weak self] _ in
            DispatchQueue.main.async { self?.failed() }
        }
        do { try server.run() } catch { failed(); return }
        DispatchQueue.global().async { [self] in
            let data = output.fileHandleForReading.availableData
            let address = String(decoding: data, as: UTF8.self).split(whereSeparator: { $0.isWhitespace })
                .first(where: { $0.hasPrefix("http://127.0.0.1:") })
            DispatchQueue.main.async { [self] in
                guard let address, let url = URL(string: String(address)) else { failed(); return }
                origin = url
                web.load(URLRequest(url: url))
            }
        }
    }

    private func failed() {
        guard !stopping else { return }
        stopping = true
        let alert = NSAlert()
        alert.messageText = russian ? "Не удалось открыть план" : "Could not open your plan"
        alert.informativeText = russian ? "Перезапустите приложение и проверьте доступ к папке данных." :
            "Restart the application and check access to the data folder."
        alert.runModal()
        NSApp.terminate(nil)
    }

    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction,
                 decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        decisionHandler(action.request.url == origin ? .allow : .cancel)
    }

    func webView(_ webView: WKWebView, runOpenPanelWith parameters: WKOpenPanelParameters,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping ([URL]?) -> Void) {
        let panel = NSOpenPanel()
        panel.allowedContentTypes = [.pdf, UTType(filenameExtension: "docx")!]
        panel.beginSheetModal(for: window) { response in
            completionHandler(response == .OK ? panel.urls : nil)
        }
    }

    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        let alert = NSAlert()
        alert.messageText = message
        alert.addButton(withTitle: "OK")
        alert.addButton(withTitle: russian ? "Отмена" : "Cancel")
        alert.beginSheetModal(for: window) { result in completionHandler(result == .alertFirstButtonReturn) }
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }

    func applicationWillTerminate(_ notification: Notification) {
        stopping = true
        input.fileHandleForWriting.closeFile()
    }
}

let app = NSApplication.shared
let delegate = PlannerApp()
app.delegate = delegate
app.setActivationPolicy(.regular)
app.run()
