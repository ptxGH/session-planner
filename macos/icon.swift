import AppKit

let folder = URL(fileURLWithPath: "dist/Planner.iconset")
try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
for size in [16, 32, 128, 256, 512] {
    for scale in [1, 2] {
        let pixels = size * scale
        let image = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: pixels, pixelsHigh: pixels,
            bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
            colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
        NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: image)
        let transform = NSAffineTransform()
        transform.scale(by: CGFloat(pixels) / 1024)
        transform.concat()
        let box = NSBezierPath(roundedRect: NSRect(x: 86, y: 86, width: 852, height: 852),
                               xRadius: 192, yRadius: 192)
        NSGradient(starting: NSColor(srgbRed: 0.36, green: 0.53, blue: 1, alpha: 1),
                   ending: NSColor(srgbRed: 0.13, green: 0.20, blue: 0.77, alpha: 1))!.draw(in: box, angle: -65)
        for offset in [0, 144, 288] {
            let path = NSBezierPath()
            let y = CGFloat(630 - offset)
            path.move(to: NSPoint(x: 240, y: y))
            path.line(to: NSPoint(x: 512, y: y-120))
            path.line(to: NSPoint(x: 784, y: y))
            if offset == 0 {
                path.line(to: NSPoint(x: 512, y: y+120))
                path.close()
            }
            path.lineJoinStyle = .round
            path.lineCapStyle = .round
            path.lineWidth = 54
            (offset == 288 ? NSColor(srgbRed: 0.52, green: 1, blue: 0.9, alpha: 1) : .white).setStroke()
            path.stroke()
        }
        NSGraphicsContext.current = nil
        let name = "icon_\(size)x\(size)" + (scale == 2 ? "@2x" : "") + ".png"
        try image.representation(using: .png, properties: [:])!.write(to: folder.appendingPathComponent(name))
    }
}
