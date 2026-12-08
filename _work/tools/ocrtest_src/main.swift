import Foundation
import ImageIO
import Vision
import CoreGraphics

let a = CommandLine.arguments
let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: a[1]) as CFURL, nil)!
let img = CGImageSourceCreateImageAtIndex(src, 0, nil)!
print("支持的版本: \(VNRecognizeTextRequest.supportedRevisions.map { $0 })")
for rev in VNRecognizeTextRequest.supportedRevisions {
    for langs in [["zh-Hans", "en-US"], ["zh-Hans"]] {
        for corr in [true, false] {
            let req = VNRecognizeTextRequest()
            req.revision = rev
            req.recognitionLevel = .accurate
            req.recognitionLanguages = langs
            req.usesLanguageCorrection = corr
            req.automaticallyDetectsLanguage = false
            let h = VNImageRequestHandler(cgImage: img, options: [:])
            do {
                try h.perform([req])
                let r = req.results ?? []
                print("[rev\(rev) \(langs) corr=\(corr)] \(r.count) 行: " + r.prefix(8).compactMap { $0.topCandidates(1).first?.string }.joined(separator: " / "))
            } catch {
                print("[rev\(rev) \(langs) corr=\(corr)] 出错: \((error as NSError).domain) \((error as NSError).code) \((error as NSError).userInfo)")
            }
        }
    }
}
