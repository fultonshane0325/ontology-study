import AVFoundation
import ImageIO
import UniformTypeIdentifiers
import Vision

// 用法: frames <视频> <输出目录> <间隔秒> <最大宽度> <是否OCR 0/1> [起始秒] [结束秒]
let a = CommandLine.arguments
let url = URL(fileURLWithPath: a[1])
let outDir = URL(fileURLWithPath: a[2])
let interval = Double(a[3]) ?? 5
let maxW = Double(a[4]) ?? 1400
let doOCR = (a.count > 5 && a[5] == "1")
let startS = a.count > 6 ? (Double(a[6]) ?? 0) : 0
let endArg = a.count > 7 ? Double(a[7]) : nil

let asset = AVURLAsset(url: url)
let dur = try await asset.load(.duration).seconds
let endS = min(endArg ?? dur, dur)
let gen = AVAssetImageGenerator(asset: asset)
gen.appliesPreferredTrackTransform = true
gen.requestedTimeToleranceBefore = CMTime(seconds: 0.3, preferredTimescale: 600)
gen.requestedTimeToleranceAfter = CMTime(seconds: 0.3, preferredTimescale: 600)
gen.maximumSize = CGSize(width: maxW, height: maxW)

func ocr(_ img: CGImage) -> String {
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.recognitionLanguages = ["zh-Hans", "en-US"]
    req.usesLanguageCorrection = true
    let h = VNImageRequestHandler(cgImage: img, options: [:])
    do { try h.perform([req]) } catch { return "" }
    guard let obs = req.results else { return "" }
    // 按从上到下、从左到右排
    let sorted = obs.sorted { (x, y) in
        if abs(x.boundingBox.midY - y.boundingBox.midY) > 0.012 { return x.boundingBox.midY > y.boundingBox.midY }
        return x.boundingBox.minX < y.boundingBox.minX
    }
    return sorted.compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\n")
}

var t = startS
var n = 0
var ocrOut = ""
while t < endS {
    let time = CMTime(seconds: t, preferredTimescale: 600)
    do {
        let (img, _) = try await gen.image(at: time)
        let name = String(format: "f_%04d.jpg", Int(t.rounded()))
        let dst = outDir.appendingPathComponent(name)
        if let d = CGImageDestinationCreateWithURL(dst as CFURL, UTType.jpeg.identifier as CFString, 1, nil) {
            CGImageDestinationAddImage(d, img, [kCGImageDestinationLossyCompressionQuality: 0.72] as CFDictionary)
            CGImageDestinationFinalize(d)
        }
        if doOCR {
            let text = ocr(img)
            ocrOut += "\n===== t=\(Int(t.rounded()))s (\(name)) =====\n\(text)\n"
        }
        n += 1
    } catch {
        FileHandle.standardError.write("失败 t=\(t): \(error)\n".data(using: .utf8)!)
    }
    t += interval
}
if doOCR {
    try ocrOut.write(to: outDir.appendingPathComponent("ocr.txt"), atomically: true, encoding: .utf8)
}
print("时长 \(dur) 秒，导出 \(n) 帧 -> \(outDir.path)")
