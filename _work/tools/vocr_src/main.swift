import AVFoundation
import ImageIO
import UniformTypeIdentifiers
import Vision
import CoreGraphics

// 用法: vocr <视频> <输出目录> <字幕间隔秒> <全帧间隔秒> <保存宽度> [起始秒] [结束秒]
let a = CommandLine.arguments
let url = URL(fileURLWithPath: a[1])
let outDir = URL(fileURLWithPath: a[2])
let subStep = Double(a[3]) ?? 0.5
let fullEvery = Double(a[4]) ?? 2.0
let saveW = Int(a[5]) ?? 1200
let startS = a.count > 6 ? (Double(a[6]) ?? 0) : 0
let endArg = a.count > 7 ? Double(a[7]) : nil

let asset = AVURLAsset(url: url)
let dur = try await asset.load(.duration).seconds
let endS = min(endArg ?? dur, dur)
let gen = AVAssetImageGenerator(asset: asset)
gen.appliesPreferredTrackTransform = true
gen.requestedTimeToleranceBefore = CMTime(seconds: 0.15, preferredTimescale: 600)
gen.requestedTimeToleranceAfter = CMTime(seconds: 0.15, preferredTimescale: 600)

struct Line { let x: CGFloat; let y: CGFloat; let h: CGFloat; let s: String }

func recognize(_ img: CGImage) -> [Line] {
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.recognitionLanguages = ["zh-Hans", "en-US"]
    req.usesLanguageCorrection = true
    let h = VNImageRequestHandler(cgImage: img, options: [:])
    do { try h.perform([req]) } catch { return [] }
    return (req.results ?? []).compactMap { o in
        guard let c = o.topCandidates(1).first else { return nil }
        let b = o.boundingBox
        return Line(x: b.minX, y: 1 - b.maxY, h: b.height, s: c.string)
    }
}

func saveJPEG(_ img: CGImage, _ dst: URL, width: Int) {
    let scale = CGFloat(width) / CGFloat(img.width)
    let hh = Int(CGFloat(img.height) * scale)
    guard let ctx = CGContext(data: nil, width: width, height: hh, bitsPerComponent: 8, bytesPerRow: 0,
                              space: CGColorSpaceCreateDeviceRGB(),
                              bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { return }
    ctx.interpolationQuality = .high
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: width, height: hh))
    guard let small = ctx.makeImage(),
          let d = CGImageDestinationCreateWithURL(dst as CFURL, UTType.jpeg.identifier as CFString, 1, nil) else { return }
    CGImageDestinationAddImage(d, small, [kCGImageDestinationLossyCompressionQuality: 0.7] as CFDictionary)
    CGImageDestinationFinalize(d)
}

var subOut = ""
var fullOut = ""
var t = startS
var i = 0
let fullStride = max(1, Int((fullEvery / subStep).rounded()))
let t0 = Date()
while t < endS {
    let time = CMTime(seconds: t, preferredTimescale: 600)
    do {
        let (img, _) = try await gen.image(at: time)
        let W = img.width, H = img.height
        // 字幕条：画面底部 16%
        let stripY = Int(Double(H) * 0.84)
        if let strip = img.cropping(to: CGRect(x: 0, y: stripY, width: W, height: H - stripY)) {
            let ls = recognize(strip).filter { $0.x > 0.12 && $0.x < 0.85 }.sorted { $0.x < $1.x }
            let s = ls.map { $0.s }.joined(separator: " ")
            subOut += String(format: "%.1f\t%@\n", t, s)
        }
        if i % fullStride == 0 {
            let name = String(format: "f_%04d.jpg", Int(t.rounded()))
            saveJPEG(img, outDir.appendingPathComponent(name), width: saveW)
            let ls = recognize(img).sorted { (p, q) in
                if abs(p.y - q.y) > 0.015 { return p.y < q.y }
                return p.x < q.x
            }
            fullOut += "\n##### t=\(Int(t.rounded())) \(name)\n"
            for l in ls {
                fullOut += String(format: "[%02d,%02d] %@\n", Int(l.y * 100), Int(l.x * 100), l.s)
            }
        }
    } catch {
        FileHandle.standardError.write("失败 t=\(t): \(error)\n".data(using: .utf8)!)
    }
    i += 1
    t = startS + Double(i) * subStep
}
try subOut.write(to: outDir.appendingPathComponent("sub.tsv"), atomically: true, encoding: .utf8)
try fullOut.write(to: outDir.appendingPathComponent("full.txt"), atomically: true, encoding: .utf8)
print(String(format: "时长 %.1f 秒，处理 %d 个采样点，用时 %.1f 秒", dur, i, Date().timeIntervalSince(t0)))
