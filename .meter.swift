// Draws "NN%" + a progress ring as one PNG (base64 to stdout).
// Usage: .meter <percent 0-100> [white|black]
import AppKit

let pct = max(0, min(100, Int(CommandLine.arguments.dropFirst().first ?? "0") ?? 0))
let ink: NSColor = (CommandLine.arguments.count > 2 && CommandLine.arguments[2] == "black") ? .black : .white
let orange = NSColor(srgbRed: 217/255, green: 119/255, blue: 87/255, alpha: 1)  // Claude orange #D97757
let text = "\(pct)%" as NSString
let font = NSFont.menuBarFont(ofSize: 0)
let attrs: [NSAttributedString.Key: Any] = [.font: font, .foregroundColor: ink]
let ts = text.size(withAttributes: attrs)

// Ring sized to match the battery's height in the menu bar (points).
let D: CGFloat = 14, lw: CGFloat = 2.5
let gap: CGFloat = 5
let H: CGFloat = 22
let W = ceil(ts.width) + gap + D + 1

let scale: CGFloat = 2
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(W * scale), pixelsHigh: Int(H * scale),
                           bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                           colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
rep.size = NSSize(width: W, height: H)
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)

// Text, vertically centered on the cap height.
text.draw(at: NSPoint(x: 0, y: (H - ts.height) / 2), withAttributes: attrs)

// Ring: faint full track, orange arc for the share left, clockwise from 12 o'clock.
let c = NSPoint(x: ceil(ts.width) + gap + D / 2, y: H / 2)
let r = (D - lw) / 2
let track = NSBezierPath()
track.appendArc(withCenter: c, radius: r, startAngle: 0, endAngle: 360)
track.lineWidth = lw
ink.withAlphaComponent(0.3).setStroke()
track.stroke()
if pct > 0 {
    let arc = NSBezierPath()
    arc.appendArc(withCenter: c, radius: r, startAngle: 90, endAngle: 90 - 360 * CGFloat(pct) / 100, clockwise: true)
    arc.lineWidth = lw
    arc.lineCapStyle = pct < 100 ? .round : .butt
    orange.setStroke()
    arc.stroke()
}

NSGraphicsContext.restoreGraphicsState()
print(rep.representation(using: .png, properties: [:])!.base64EncodedString())
