// Helper for building and testing Paperf. macOS with the Xcode command line tools.
//   paperftool tables <font file> <folder>            write each sfnt table to <folder>/<tag>.bin
//   paperftool dump   <font file> <wght>              outlines, advances and cmap at one weight, as JSON
//   paperftool paths  <font file | font name> <wght or -> <text file> [features]   one shaped line as an SVG path, 1000 units to the type size
//   paperftool render <font file | font name> <wght or -> <em px> <line step px> <text file> <out.png> [features, e.g. calt=0,zero=1]
//   paperftool ocr    <image.png> [accurate|fast] [revision]
//   paperftool batch  <jobs.json>                     draw, roughen and read many pages in one run, as JSON
//   paperftool woff2  <in.ttf> <out.woff2>
//   paperftool kern   <font file> <wght>              kerning of every pair of encoded characters, as JSON
import AppKit
import CoreText
import Vision
import ImageIO
import UniformTypeIdentifiers
import Compression

let a = CommandLine.arguments
func fail(_ s: String) -> Never { FileHandle.standardError.write((s + "\n").data(using: .utf8)!); exit(1) }
let WGHT = NSNumber(value: 2003265652)

func descriptor(_ path: String) -> CTFontDescriptor {
    guard let data = try? Data(contentsOf: URL(fileURLWithPath: path)),
          let ds = CTFontManagerCreateFontDescriptorsFromData(data as CFData) as? [CTFontDescriptor], let d = ds.first else { fail("The system could not read the font file \(path).") }
    return d
}
func font(_ path: String, _ wght: String, _ size: CGFloat) -> CTFont {
    var d: CTFontDescriptor
    if path.contains("/") || path.hasSuffix(".ttf") || path.hasSuffix(".woff2") || path.hasSuffix(".woff") { d = descriptor(path) }
    else { return CTFontCreateWithName(path as CFString, size, nil) }
    // "400", or "400+MONO=1" to set other axes of a variable font as well
    for (i, part) in wght.split(separator: "+").enumerated() {
        let kv = part.split(separator: "=")
        if i == 0, kv.count == 1, let w = Double(part) { d = CTFontDescriptorCreateCopyWithVariation(d, WGHT, CGFloat(w)) }
        else if kv.count == 2, let v = Double(kv[1]) { d = CTFontDescriptorCreateCopyWithVariation(d, NSNumber(value: tag(String(kv[0]))), CGFloat(v)) }
    }
    return CTFontCreateWithFontDescriptor(d, size, nil)
}
func tag(_ s: String) -> UInt32 { var v: UInt32 = 0; for b in s.utf8 { v = (v << 8) | UInt32(b) }; return v }
func encoded(_ f: CTFont) -> [(UInt32, CGGlyph)] {
    var out: [(UInt32, CGGlyph)] = []
    let cs = CTFontCopyCharacterSet(f) as CharacterSet
    for cp in UInt32(0x20)...UInt32(0xFFFF) {
        guard let u = Unicode.Scalar(cp), cs.contains(u) else { continue }
        var ch = [UniChar(cp)]; var g = [CGGlyph(0)]
        if CTFontGetGlyphsForCharacters(f, &ch, &g, 1), g[0] != 0 { out.append((cp, g[0])) }
    }
    return out
}


// track: room added after every character, in thousandths of the type size
func draw(_ spec: String, _ wght: String, _ size: CGFloat, _ step: CGFloat, _ lines: [String], _ features: String, _ track: CGFloat = 0) -> ([UInt8], Int, Int, String) {
    var f = font(spec, wght, size)
    if !features.isEmpty {
        var settings: [[CFString: Any]] = []
        for kv in features.split(separator: ",") { let p = kv.split(separator: "="); settings.append([kCTFontOpenTypeFeatureTag: String(p[0]), kCTFontOpenTypeFeatureValue: Int(p[1])!]) }
        let d = CTFontDescriptorCreateCopyWithAttributes(CTFontCopyFontDescriptor(f), [kCTFontFeatureSettingsAttribute: settings] as CFDictionary)
        f = CTFontCreateWithFontDescriptor(d, size, nil)
    }
    let pad: CGFloat = 40
    var widest: CGFloat = 0
    var ctlines: [CTLine] = []
    for l in lines {
        var at: [NSAttributedString.Key: Any] = [.font: f, .foregroundColor: NSColor.black]
        if track != 0 { at[.kern] = track * size / 1000 }           // any value here also turns the font's own pair kerning off
        let line = CTLineCreateWithAttributedString(NSAttributedString(string: l, attributes: at))
        widest = max(widest, CGFloat(CTLineGetTypographicBounds(line, nil, nil, nil)))
        ctlines.append(line)
    }
    let W = Int(ceil(widest + 2 * pad)), H = Int(ceil(CGFloat(lines.count) * step + 2 * pad))
    var buf = [UInt8](repeating: 255, count: W * H)
    buf.withUnsafeMutableBytes { raw in
        let ctx = CGContext(data: raw.baseAddress, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
        ctx.setFillColor(gray: 1, alpha: 1); ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))
        ctx.setShouldAntialias(true); ctx.setShouldSmoothFonts(false)
        for (i, line) in ctlines.enumerated() {
            ctx.textPosition = CGPoint(x: pad, y: CGFloat(H) - (pad + CGFloat(i) * step + size * 0.9))
            CTLineDraw(line, ctx)
        }
    }
    return (buf, W, H, CTFontCopyPostScriptName(f) as String)
}
func image(_ buf: [UInt8], _ W: Int, _ H: Int) -> CGImage {
    let prov = CGDataProvider(data: Data(buf) as CFData)!
    return CGImage(width: W, height: H, bitsPerComponent: 8, bitsPerPixel: 8, bytesPerRow: W, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.none.rawValue), provider: prov, decode: nil, shouldInterpolate: false, intent: .defaultIntent)!
}
func savePNG(_ img: CGImage, _ path: String) {
    let dest = CGImageDestinationCreateWithURL(URL(fileURLWithPath: path) as CFURL, UTType.png.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(dest, img, nil); CGImageDestinationFinalize(dest)
}
// A rough scan: a box blur of the given radius, then noise. The same seed gives the same picture.
func scan(_ src: [UInt8], _ W: Int, _ H: Int, _ r: Int, _ sigma: Double, _ seed: UInt64) -> [UInt8] {
    var a = src
    if r > 0 {
        var b = a
        for y in 0..<H { var pre = [Int](repeating: 0, count: W + 1); for x in 0..<W { pre[x + 1] = pre[x] + Int(a[y * W + x]) }
            for x in 0..<W { let lo = max(0, x - r), hi = min(W, x + r + 1); b[y * W + x] = UInt8((pre[hi] - pre[lo]) / (hi - lo)) } }
        for x in 0..<W { var pre = [Int](repeating: 0, count: H + 1); for y in 0..<H { pre[y + 1] = pre[y] + Int(b[y * W + x]) }
            for y in 0..<H { let lo = max(0, y - r), hi = min(H, y + r + 1); a[y * W + x] = UInt8((pre[hi] - pre[lo]) / (hi - lo)) } }
    }
    if sigma > 0 {
        var s = seed &+ 0x9E3779B97F4A7C15
        func next() -> Double { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return Double(s >> 11) / Double(1 << 53) }
        for i in 0..<a.count {
            let u = max(next(), 1e-12), v = next()
            let g = (-2 * log(u)).squareRoot() * cos(2 * Double.pi * v)
            a[i] = UInt8(max(0, min(255, Double(a[i]) + g * sigma)))
        }
    }
    return a
}
func recognize(_ img: CGImage, _ level: String) -> [[Any]] {
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = level == "fast" ? .fast : .accurate
    req.usesLanguageCorrection = false
    req.recognitionLanguages = ["en-US"]
    try! VNImageRequestHandler(cgImage: img, options: [:]).perform([req])
    return (req.results ?? []).map { [Double($0.boundingBox.midY), Double($0.boundingBox.minX), $0.topCandidates(1).first?.string ?? ""] }
}

guard a.count >= 2 else { fail("usage: paperftool tables|dump|render|ocr|woff2|kern ...") }
switch a[1] {
case "tables":
    let f = CTFontCreateWithFontDescriptor(descriptor(a[2]), 1000, nil)
    let all = ["GDEF", "GPOS", "GSUB", "HVAR", "MVAR", "OS/2", "STAT", "avar", "cmap", "fvar", "gasp", "glyf", "gvar", "head", "hhea", "hmtx", "loca", "maxp", "name", "post", "prep", "fpgm", "cvt ", "kern", "meta"]
    for t in all {
        if let d = CTFontCopyTable(f, CTFontTableTag(tag(t)), []) as Data? {
            try! d.write(to: URL(fileURLWithPath: a[3] + "/" + t.replacingOccurrences(of: "/", with: "_").trimmingCharacters(in: .whitespaces) + ".bin"))
            print(t, d.count)
        }
    }
case "dump":
    let base = CTFontCreateWithFontDescriptor(descriptor(a[2]), 1000, nil)
    let upm = CGFloat(CTFontGetUnitsPerEm(base))
    let f = font(a[2], a[3], upm)
    var o: [String: Any] = ["upm": upm, "ascent": CTFontGetAscent(f), "descent": CTFontGetDescent(f), "xHeight": CTFontGetXHeight(f), "capHeight": CTFontGetCapHeight(f), "underlinePosition": CTFontGetUnderlinePosition(f), "underlineThickness": CTFontGetUnderlineThickness(f)]
    var cm: [String: Int] = [:]
    for (cp, g) in encoded(f) { cm[String(cp)] = Int(g) }
    o["cmap"] = cm
    var glyphs: [[String: Any]] = []
    for gi in 0..<CTFontGetGlyphCount(f) {
        var g = CGGlyph(gi); var adv = CGSize.zero
        CTFontGetAdvancesForGlyphs(f, .horizontal, &g, &adv, 1)
        var contours: [[[Double]]] = []; var cur: [[Double]] = []
        if let p = CTFontCreatePathForGlyph(f, g, nil) {
            p.applyWithBlock { e in
                let el = e.pointee
                switch el.type {
                case .moveToPoint: if !cur.isEmpty { contours.append(cur) }; cur = [[Double(el.points[0].x), Double(el.points[0].y), 1]]
                case .addLineToPoint: cur.append([Double(el.points[0].x), Double(el.points[0].y), 1])
                case .addQuadCurveToPoint: cur.append([Double(el.points[0].x), Double(el.points[0].y), 0]); cur.append([Double(el.points[1].x), Double(el.points[1].y), 1])
                case .addCurveToPoint: cur.append([Double(el.points[0].x), Double(el.points[0].y), 2]); cur.append([Double(el.points[1].x), Double(el.points[1].y), 2]); cur.append([Double(el.points[2].x), Double(el.points[2].y), 1])
                case .closeSubpath: if !cur.isEmpty { contours.append(cur); cur = [] }
                @unknown default: break
                }
            }
            if !cur.isEmpty { contours.append(cur) }
        }
        glyphs.append(["gid": gi, "adv": Double(adv.width), "contours": contours])
    }
    o["glyphs"] = glyphs
    FileHandle.standardOutput.write(try! JSONSerialization.data(withJSONObject: o, options: []))
case "kern":
    let base = CTFontCreateWithFontDescriptor(descriptor(a[2]), 1000, nil)
    let upm = CGFloat(CTFontGetUnitsPerEm(base))
    let f = font(a[2], a[3], upm)
    let cs = encoded(f).filter { $0.0 < 0x2100 }
    var out: [[Int]] = []
    for (l, lg) in cs {
        var lgv = lg; var nominal = CGSize.zero
        CTFontGetAdvancesForGlyphs(f, .horizontal, &lgv, &nominal, 1)
        for (r, rg) in cs {
            let s = String(Character(Unicode.Scalar(l)!)) + String(Character(Unicode.Scalar(r)!))
            let line = CTLineCreateWithAttributedString(NSAttributedString(string: s, attributes: [.font: f, .ligature: 0]))
            guard let runs = CTLineGetGlyphRuns(line) as? [CTRun], runs.count == 1, CTRunGetGlyphCount(runs[0]) == 2 else { continue }
            var advs = [CGSize](repeating: .zero, count: 2); var gs = [CGGlyph](repeating: 0, count: 2)
            CTRunGetAdvances(runs[0], CFRange(location: 0, length: 2), &advs); CTRunGetGlyphs(runs[0], CFRange(location: 0, length: 2), &gs)
            if gs[0] != lg || gs[1] != rg { continue }
            let k = Int((advs[0].width - nominal.width).rounded())
            if k != 0 { out.append([Int(lg), Int(rg), k]) }
        }
    }
    FileHandle.standardOutput.write(try! JSONSerialization.data(withJSONObject: out, options: []))
case "render":
    let lines = try! String(contentsOfFile: a[6], encoding: .utf8).split(separator: "\n", omittingEmptySubsequences: false).map(String.init)
    let (buf, W, H, name) = draw(a[2], a[3], CGFloat(Double(a[4])!), CGFloat(Double(a[5])!), lines, a.count > 8 ? a[8] : "")
    savePNG(image(buf, W, H), a[7])
    try! Data(buf).write(to: URL(fileURLWithPath: a[7] + ".gray"))        // the same picture, one byte per pixel
    print("{\"width\": \(W), \"height\": \(H), \"font\": \"\(name)\"}")
case "paths":
    // one line of text as an outline, shaped by the system with the font's own rules, for a drawing. Units: 1000 to the type size, y down.
    let text = try! String(contentsOfFile: a[4], encoding: .utf8).split(separator: "\n").map(String.init).first ?? ""
    var f = font(a[2], a[3], 1000)
    if a.count > 5 && !a[5].isEmpty {
        var settings: [[CFString: Any]] = []
        for kv in a[5].split(separator: ",") { let p = kv.split(separator: "="); settings.append([kCTFontOpenTypeFeatureTag: String(p[0]), kCTFontOpenTypeFeatureValue: Int(p[1])!]) }
        f = CTFontCreateWithFontDescriptor(CTFontDescriptorCreateCopyWithAttributes(CTFontCopyFontDescriptor(f), [kCTFontFeatureSettingsAttribute: settings] as CFDictionary), 1000, nil)
    }
    let line = CTLineCreateWithAttributedString(NSAttributedString(string: text, attributes: [.font: f]))
    var d = ""
    func n(_ v: CGFloat) -> String { return String(Int(v.rounded())) }
    for run in CTLineGetGlyphRuns(line) as! [CTRun] {
        let count = CTRunGetGlyphCount(run)
        var gs = [CGGlyph](repeating: 0, count: count), ps = [CGPoint](repeating: .zero, count: count)
        CTRunGetGlyphs(run, CFRange(location: 0, length: 0), &gs); CTRunGetPositions(run, CFRange(location: 0, length: 0), &ps)
        let rf = (CTRunGetAttributes(run) as NSDictionary)[kCTFontAttributeName as String] as! CTFont
        for i in 0..<count {
            guard let path = CTFontCreatePathForGlyph(rf, gs[i], nil) else { continue }
            let ox = ps[i].x, oy = ps[i].y
            path.applyWithBlock { e in
                let q = e.pointee.points
                switch e.pointee.type {
                case .moveToPoint: d += "M\(n(q[0].x + ox)) \(n(-(q[0].y + oy)))"
                case .addLineToPoint: d += "L\(n(q[0].x + ox)) \(n(-(q[0].y + oy)))"
                case .addQuadCurveToPoint: d += "Q\(n(q[0].x + ox)) \(n(-(q[0].y + oy))) \(n(q[1].x + ox)) \(n(-(q[1].y + oy)))"
                case .addCurveToPoint: d += "C\(n(q[0].x + ox)) \(n(-(q[0].y + oy))) \(n(q[1].x + ox)) \(n(-(q[1].y + oy))) \(n(q[2].x + ox)) \(n(-(q[2].y + oy)))"
                case .closeSubpath: d += "Z"
                @unknown default: break
                }
            }
        }
    }
    let w = CGFloat(CTLineGetTypographicBounds(line, nil, nil, nil))
    let o: [String: Any] = ["width": Double(w), "d": d, "font": CTFontCopyPostScriptName(f) as String]
    print(String(data: try! JSONSerialization.data(withJSONObject: o), encoding: .utf8)!)
case "batch":
    // jobs: [{"id", "font", "wght", "em", "step", "lines": [...], "features", "track", "scans": [[radius, sigma, seed], ...], "levels": ["accurate", "fast"], "save"}]
    let jobs = try! JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: a[2]))) as! [[String: Any]]
    var out: [[String: Any]] = []
    for j in jobs {
        let (buf, W, H, name) = draw(j["font"] as! String, j["wght"] as? String ?? "-", CGFloat(j["em"] as! Double), CGFloat(j["step"] as! Double), j["lines"] as! [String], j["features"] as? String ?? "", CGFloat(j["track"] as? Double ?? 0))
        for (k, sc) in (j["scans"] as! [[Double]]).enumerated() {
            let px = scan(buf, W, H, Int(sc[0]), sc[1], UInt64(sc.count > 2 ? sc[2] : 7))       // the third number seeds the noise
            let img = image(px, W, H)
            if let save = j["save"] as? String { savePNG(img, save + "-\(k).png") }
            for level in j["levels"] as! [String] {
                out.append(["id": j["id"] as Any, "font": name, "scan": k, "level": level, "width": W, "height": H, "lines": recognize(img, level)])
            }
        }
    }
    FileHandle.standardOutput.write(try! JSONSerialization.data(withJSONObject: out, options: []))
case "ocr":
    guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: a[2]) as CFURL, nil), let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { fail("Could not open the image.") }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = (a.count > 3 && a[3] == "fast") ? .fast : .accurate
    if a.count > 4, let r = Int(a[4]) { req.revision = r }
    req.usesLanguageCorrection = false
    req.recognitionLanguages = ["en-US"]
    try! VNImageRequestHandler(cgImage: img, options: [:]).perform([req])
    let obs = (req.results ?? []).sorted { $0.boundingBox.midY > $1.boundingBox.midY }
    for o in obs { print(o.topCandidates(1).first?.string ?? "") }
case "woff2":
    // WOFF2 with untransformed tables: a header, a table directory, and one Brotli stream.
    let d = [UInt8](try! Data(contentsOf: URL(fileURLWithPath: a[2])))
    func u16(_ o: Int) -> Int { Int(d[o]) << 8 | Int(d[o + 1]) }
    func u32(_ o: Int) -> Int { Int(d[o]) << 24 | Int(d[o + 1]) << 16 | Int(d[o + 2]) << 8 | Int(d[o + 3]) }
    let known = ["cmap", "head", "hhea", "hmtx", "maxp", "name", "OS/2", "post", "cvt ", "fpgm", "glyf", "loca", "prep", "CFF ", "VORG", "EBDT", "EBLC", "gasp", "hdmx", "kern", "LTSH", "PCLT", "VDMX", "vhea", "vmtx", "BASE", "GDEF", "GPOS", "GSUB", "EBSC", "JSTF", "MATH", "CBDT", "CBLC", "COLR", "CPAL", "SVG ", "sbix", "acnt", "avar", "bdat", "bloc", "bsln", "cvar", "fdsc", "feat", "fmtx", "fvar", "gvar", "hsty", "just", "lcar", "mort", "morx", "opbd", "prop", "trak", "Zapf", "Silf", "Glat", "Gloc", "Feat", "Sill"]
    let n = u16(4)
    var recs: [(String, Int, Int)] = []
    for i in 0..<n { let o = 12 + 16 * i; recs.append((String(bytes: d[o..<o + 4], encoding: .isoLatin1)!, u32(o + 8), u32(o + 12))) }
    if let li = recs.firstIndex(where: { $0.0 == "loca" }) {             // loca goes straight after glyf
        let loca = recs.remove(at: li)
        if let gi = recs.firstIndex(where: { $0.0 == "glyf" }) { recs.insert(loca, at: gi + 1) } else { recs.insert(loca, at: li) }
    }
    func b128(_ v: Int) -> [UInt8] { var out: [UInt8] = [UInt8(v & 0x7f)]; var x = v >> 7; while x > 0 { out.insert(UInt8(x & 0x7f) | 0x80, at: 0); x >>= 7 }; return out }
    var dir: [UInt8] = []; var stream: [UInt8] = []; var total = 12 + 16 * n
    for (t, off, len) in recs {
        let idx = known.firstIndex(of: t)
        let xform: UInt8 = (t == "glyf" || t == "loca") ? 0xC0 : 0x00       // 3 means "not transformed" for glyf and loca
        if let i = idx { dir.append(UInt8(i) | xform) } else { dir.append(63 | xform); dir.append(contentsOf: Array(t.utf8)) }
        dir.append(contentsOf: b128(len))
        stream.append(contentsOf: d[off..<off + len])
        total += (len + 3) & ~3
    }
    var comp = [UInt8](repeating: 0, count: stream.count + 4096)
    let cn = compression_encode_buffer(&comp, comp.count, stream, stream.count, nil, COMPRESSION_BROTLI)
    guard cn > 0 else { fail("Brotli failed.") }
    func be32(_ v: Int) -> [UInt8] { [UInt8((v >> 24) & 255), UInt8((v >> 16) & 255), UInt8((v >> 8) & 255), UInt8(v & 255)] }
    func be16(_ v: Int) -> [UInt8] { [UInt8((v >> 8) & 255), UInt8(v & 255)] }
    let length = (48 + dir.count + cn + 3) & ~3                          // the whole file, padded to four bytes
    var out: [UInt8] = Array("wOF2".utf8) + Array(d[0..<4]) + be32(length) + be16(n) + be16(0) + be32(total) + be32(cn) + be16(1) + be16(0) + be32(0) + be32(0) + be32(0) + be32(0) + be32(0)
    out += dir + comp[0..<cn]
    while out.count % 4 != 0 { out.append(0) }
    precondition(out.count == length)
    try! Data(out).write(to: URL(fileURLWithPath: a[3]))
    print("\(a[3]) \(out.count) bytes")
default: fail("unknown command")
}
