import Foundation
import ImageIO
import UniformTypeIdentifiers
import CoreGraphics
import CoreText

// 用法: montage <输出.jpg> <列数> <格宽> <格高> <图1> <图2> ...
let a = CommandLine.arguments
let out = URL(fileURLWithPath: a[1])
let cols = Int(a[2])!, cw = Int(a[3])!, ch = Int(a[4])!
let files = Array(a[5...])
let rows = Int((Double(files.count) / Double(cols)).rounded(.up))
let W = cols * cw, H = rows * ch
let rgb = CGColorSpaceCreateDeviceRGB()
let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0, space: rgb, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
ctx.setFillColor(CGColor(red: 0.1, green: 0.1, blue: 0.12, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))
ctx.interpolationQuality = .high
let font = CTFontCreateWithName("Menlo-Bold" as CFString, 13, nil)
for (k, f) in files.enumerated() {
    guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: f) as CFURL, nil), let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { continue }
    let c = k % cols, r = k / cols
    let x = c * cw, y = H - (r + 1) * ch
    // 只取视频区域（去掉左右黑边）
    let iw = img.width, ih = img.height
    let crop = img.cropping(to: CGRect(x: Int(Double(iw) * 0.09), y: 0, width: Int(Double(iw) * 0.82), height: ih)) ?? img
    ctx.draw(crop, in: CGRect(x: x + 1, y: y + 1, width: cw - 2, height: ch - 2))
    let base = (f as NSString).lastPathComponent
    let secs = Int(base.replacingOccurrences(of: "f_", with: "").replacingOccurrences(of: ".jpg", with: "")) ?? 0
    let label = String(format: " %d:%02d ", secs / 60, secs % 60)
    let attr: [NSAttributedString.Key: Any] = [
        NSAttributedString.Key(kCTFontAttributeName as String): font,
        NSAttributedString.Key(kCTForegroundColorAttributeName as String): CGColor(red: 1, green: 0.9, blue: 0.2, alpha: 1)]
    let line = CTLineCreateWithAttributedString(NSAttributedString(string: label, attributes: attr))
    ctx.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 0.75)); ctx.fill(CGRect(x: x + 2, y: y + ch - 19, width: 46, height: 17))
    ctx.textPosition = CGPoint(x: x + 3, y: y + ch - 15)
    CTLineDraw(line, ctx)
}
let d = CGImageDestinationCreateWithURL(out as CFURL, UTType.jpeg.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(d, ctx.makeImage()!, [kCGImageDestinationLossyCompressionQuality: 0.72] as CFDictionary)
CGImageDestinationFinalize(d)
print("\(out.lastPathComponent): \(files.count) 格 \(W)x\(H)")
