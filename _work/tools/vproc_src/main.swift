import AVFoundation
import ImageIO
import UniformTypeIdentifiers
import CoreGraphics
import CoreText

// 用法: vproc <视频> <输出目录> [步长秒=0.5] [起始秒] [结束秒]
// 输出: sub_XX.jpg（去重后的字幕条拼图，带时间）、f_SSSS.jpg（每秒一帧 1200 宽）、diff.tsv（画面变化量）
let a = CommandLine.arguments
let url = URL(fileURLWithPath: a[1])
let outDir = URL(fileURLWithPath: a[2])
let step = a.count > 3 ? (Double(a[3]) ?? 0.5) : 0.5
let startS = a.count > 4 ? (Double(a[4]) ?? 0) : 0
let endArg = a.count > 5 ? Double(a[5]) : nil

let asset = AVURLAsset(url: url)
let dur = try await asset.load(.duration).seconds
let endS = min(endArg ?? dur, dur)
let gen = AVAssetImageGenerator(asset: asset)
gen.appliesPreferredTrackTransform = true
gen.requestedTimeToleranceBefore = CMTime(seconds: 0.12, preferredTimescale: 600)
gen.requestedTimeToleranceAfter = CMTime(seconds: 0.12, preferredTimescale: 600)

let rgb = CGColorSpaceCreateDeviceRGB()
let grayCS = CGColorSpaceCreateDeviceGray()

func scaled(_ img: CGImage, _ w: Int, _ h: Int) -> CGImage? {
    guard let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0, space: rgb,
                              bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { return nil }
    ctx.interpolationQuality = .high
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
    return ctx.makeImage()
}
func grayBytes(_ img: CGImage, _ w: Int, _ h: Int) -> [UInt8] {
    var buf = [UInt8](repeating: 0, count: w * h)
    buf.withUnsafeMutableBytes { p in
        if let ctx = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w, space: grayCS,
                               bitmapInfo: CGImageAlphaInfo.none.rawValue) {
            ctx.interpolationQuality = .medium
            ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
        }
    }
    return buf
}
func saveJPEG(_ img: CGImage, _ dst: URL, q: Double) {
    guard let d = CGImageDestinationCreateWithURL(dst as CFURL, UTType.jpeg.identifier as CFString, 1, nil) else { return }
    CGImageDestinationAddImage(d, img, [kCGImageDestinationLossyCompressionQuality: q] as CFDictionary)
    CGImageDestinationFinalize(d)
}

// —— 字幕拼图 ——
let cellW = 700, cellH = 75, labelW = 47, stripW = 653, cols = 2, rows = 11
var pendingStrips: [(Double, CGImage)] = []
var sheetNo = 0
func flushSheet(force: Bool) {
    while pendingStrips.count >= cols * rows || (force && !pendingStrips.isEmpty) {
        let batch = Array(pendingStrips.prefix(cols * rows))
        pendingStrips.removeFirst(batch.count)
        let W = cellW * cols
        let usedRows = min(rows, Int((Double(batch.count) / Double(cols)).rounded(.up)))
        let H = cellH * usedRows
        guard let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0, space: rgb,
                                  bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { return }
        ctx.setFillColor(CGColor(red: 0.12, green: 0.12, blue: 0.14, alpha: 1))
        ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))
        let font = CTFontCreateWithName("Menlo-Bold" as CFString, 13, nil)
        for (k, (t, im)) in batch.enumerated() {
            // 先填满第一列再第二列，方便按时间顺序竖着读
            let c = k / usedRows, r = k % usedRows
            let x = c * cellW, y = H - (r + 1) * cellH
            ctx.draw(im, in: CGRect(x: x + labelW, y: y + 1, width: stripW, height: cellH - 2))
            let mm = Int(t) / 60, ss = Int(t) % 60
            let label = String(format: "%d:%02d", mm, ss)
            let attr: [NSAttributedString.Key: Any] = [
                NSAttributedString.Key(kCTFontAttributeName as String): font,
                NSAttributedString.Key(kCTForegroundColorAttributeName as String): CGColor(red: 1, green: 0.85, blue: 0.3, alpha: 1)]
            let line = CTLineCreateWithAttributedString(NSAttributedString(string: label, attributes: attr))
            ctx.textPosition = CGPoint(x: x + 4, y: y + cellH / 2 - 5)
            CTLineDraw(line, ctx)
        }
        sheetNo += 1
        if let out = ctx.makeImage() {
            saveJPEG(out, outDir.appendingPathComponent(String(format: "sub_%02d.jpg", sheetNo)), q: 0.78)
        }
        if !force { break }
    }
}

let mW = 200, mH = 40           // 字幕中心区掩码尺寸
let gW = 96, gH = 40            // 主画面缩略尺寸
var lastKeptMask: [Bool]? = nil
var lastKeptInk = 0
var cand: (Double, CGImage, [Bool], Int)? = nil   // 刚检测到的新字幕，等下一采样点确认
var prevGray: [UInt8]? = nil
var diffOut = "t\tmainDiff\tink\tinkDiff\tnewSub\n"
var subCount = 0
var i = 0
var t = startS
let t0 = Date()

func maskDiff(_ m1: [Bool], _ m2: [Bool]) -> Int { var d = 0; for k in 0..<m1.count where m1[k] != m2[k] { d += 1 }; return d }

while t < endS {
    do {
        let (img, _) = try await gen.image(at: CMTime(seconds: t, preferredTimescale: 600))
        let W = img.width, H = img.height
        // 每整秒存一帧
        if abs(t - t.rounded()) < 0.01 {
            if let s = scaled(img, 1200, Int(Double(H) * 1200.0 / Double(W))) {
                saveJPEG(s, outDir.appendingPathComponent(String(format: "f_%04d.jpg", Int(t.rounded()))), q: 0.7)
            }
        }
        // 主画面变化量（视频区域、字幕条以上）
        var mainDiff = 0.0
        if let mainImg = img.cropping(to: CGRect(x: Int(Double(W) * 0.09), y: Int(Double(H) * 0.06), width: Int(Double(W) * 0.82), height: Int(Double(H) * 0.74))) {
            let g = grayBytes(mainImg, gW, gH)
            if let p = prevGray { var s = 0; for k in 0..<g.count { s += abs(Int(g[k]) - Int(p[k])) }; mainDiff = Double(s) / Double(g.count) }
            prevGray = g
        }
        // 字幕条
        var ink = 0, inkDiffPct = 0.0, isNew = 0
        let sx = Int(Double(W) * 0.16), sy = Int(Double(H) * 0.815), sw = Int(Double(W) * 0.68), sh = Int(Double(H) * 0.17)
        if let strip = img.cropping(to: CGRect(x: sx, y: sy, width: sw, height: sh)),
           let center = img.cropping(to: CGRect(x: Int(Double(W) * 0.33), y: sy, width: Int(Double(W) * 0.34), height: sh)) {
            let g = grayBytes(center, mW, mH)
            let m = g.map { $0 < 100 }
            ink = m.reduce(0) { $0 + ($1 ? 1 : 0) }
            let small = scaled(strip, stripW, cellH - 2)
            // 如果有候选：看当前是否与候选相同，相同则用当前这张（更稳定），否则直接用候选那张
            if let c = cand {
                let d = maskDiff(c.2, m)
                let same = Double(d) / Double(max(c.3, ink, 60)) < 0.25
                if same, let s = small { pendingStrips.append((c.0, s)) } else { pendingStrips.append((c.0, c.1)) }
                lastKeptMask = c.2; lastKeptInk = c.3
                if same { lastKeptMask = m; lastKeptInk = ink }
                cand = nil
                subCount += 1
                flushSheet(force: false)
            }
            if let lk = lastKeptMask {
                let d = maskDiff(lk, m)
                inkDiffPct = Double(d) / Double(max(lastKeptInk, ink, 60))
            } else { inkDiffPct = 9 }
            if inkDiffPct >= 0.25 && ink >= 120, let s = small {
                cand = (t, s, m, ink); isNew = 1
            } else if inkDiffPct >= 0.25 && ink < 120 {
                // 字幕消失：重置，使同一句再次出现也会被记录
                lastKeptMask = m; lastKeptInk = ink
            }
        }
        diffOut += String(format: "%.1f\t%.2f\t%d\t%.2f\t%d\n", t, mainDiff, ink, inkDiffPct, isNew)
    } catch {
        FileHandle.standardError.write("失败 t=\(t): \(error)\n".data(using: .utf8)!)
    }
    i += 1
    t = startS + Double(i) * step
}
if let c = cand { pendingStrips.append((c.0, c.1)); subCount += 1 }
flushSheet(force: true)
try diffOut.write(to: outDir.appendingPathComponent("diff.tsv"), atomically: true, encoding: .utf8)
print(String(format: "时长 %.1f 秒，采样 %d 次，字幕 %d 条，拼图 %d 张，用时 %.1f 秒", dur, i, subCount, sheetNo, Date().timeIntervalSince(t0)))
