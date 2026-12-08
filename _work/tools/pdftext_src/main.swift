import Foundation
import PDFKit

// 用法: pdftext <pdf> <输出目录>   输出: 全文 full.txt（每页带页码标记）、目录 outline.txt
let a = CommandLine.arguments
guard let doc = PDFDocument(url: URL(fileURLWithPath: a[1])) else { print("打不开 PDF"); exit(1) }
let outDir = URL(fileURLWithPath: a[2])
var full = ""
for i in 0..<doc.pageCount {
    let s = doc.page(at: i)?.string ?? ""
    full += "\n\n<<<第 \(i + 1) 页>>>\n" + s
}
try full.write(to: outDir.appendingPathComponent("full.txt"), atomically: true, encoding: .utf8)

var ol = ""
func walk(_ o: PDFOutline, _ depth: Int) {
    for k in 0..<o.numberOfChildren {
        guard let c = o.child(at: k) else { continue }
        var pno = -1
        if let p = c.destination?.page { pno = doc.index(for: p) + 1 }
        ol += String(repeating: "  ", count: depth) + (c.label ?? "") + "  …… p\(pno)\n"
        walk(c, depth + 1)
    }
}
if let root = doc.outlineRoot { walk(root, 0) }
try ol.write(to: outDir.appendingPathComponent("outline.txt"), atomically: true, encoding: .utf8)
print("页数 \(doc.pageCount)，全文 \(full.count) 字，目录 \(ol.split(separator: "\n").count) 条")
if let attrs = doc.documentAttributes { print(attrs) }
