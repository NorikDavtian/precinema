// Cut a character out of a reference sheet: one transparent picture per view, for a figure's `cutout`.
//
//   swift tools/cutout.swift sheet.jpg out/lyla --views front,front_right,left,back,face,face_right
//
//   --views   what each panel shows, left to right then top to bottom. `-` skips a panel.
//   --grid    columns x rows, 3x2 unless given
//   --cols    panel edges in pixels instead of even columns: 0,350,680,1024
//   --height  tallest a picture is written, 900 unless given
//   --as      the folder's path as the scene will name it, written into cutout.json; the out folder unless given
//
// It also writes cutout.json, the figure's `cutout` ready to paste: every body view, and `close`, the sharper
// portrait laid over the head of the view it matches when a camera is near. A `face` is kept from the chin up.
//
// front_left means the character is turned toward the LEFT edge of the picture, front_right toward the right.
// Needs macOS 14 or later: the person is found by Apple's Vision, on this machine. Nothing is uploaded.
import AppKit
import CoreImage
import Vision

func fail(_ s: String) -> Never { FileHandle.standardError.write((s + "\n").data(using: .utf8)!); exit(1) }
var args = Array(CommandLine.arguments.dropFirst()), opt: [String: String] = [:], plain: [String] = []
while !args.isEmpty { let a = args.removeFirst(); if a.hasPrefix("--") { if args.isEmpty { fail("\(a) needs a value") }; opt[String(a.dropFirst(2))] = args.removeFirst() } else { plain.append(a) } }
guard plain.count == 2, let names = opt["views"]?.split(separator: ",").map(String.init) else { fail("usage: swift cutout.swift <sheet> <out folder> --views front,front_right,left,back [--grid 3x2] [--cols 0,350,680] [--height 900]") }
let known: Set<String> = ["front", "front_left", "front_right", "left", "right", "back_left", "back_right", "back", "face", "face_left", "face_right", "-"]
for n in names where !known.contains(n) { fail("Unknown view \(n). One of: \(known.sorted().joined(separator: ", "))") }
guard let sheet = CIImage(contentsOf: URL(fileURLWithPath: plain[0]), options: [.applyOrientationProperty: true]) else { fail("Cannot read \(plain[0])") }
let W = sheet.extent.width, H = sheet.extent.height, grid = (opt["grid"] ?? "3x2").split(separator: "x").compactMap { Int($0) }
guard grid.count == 2, grid[0] > 0, grid[1] > 0 else { fail("--grid is columns x rows, such as 3x2") }
let edges = opt["cols"]?.split(separator: ",").compactMap { Double($0) }.map { CGFloat($0) } ?? (0...grid[0]).map { W * CGFloat($0) / CGFloat(grid[0]) }
let cols = edges.count - 1, tall = CGFloat(Double(opt["height"] ?? "900") ?? 900), ctx = CIContext()
if cols < 1 { fail("--cols needs at least two edges") }
if names.count > cols * grid[1] { fail("\(names.count) views for \(cols * grid[1]) panels") }
/// The smallest box around what is not transparent.
func solid(_ i: CIImage) throws -> CGRect {
    let e = i.extent.integral, w = Int(e.width), h = Int(e.height); var px = [UInt8](repeating: 0, count: w * h * 4)
    ctx.render(i, toBitmap: &px, rowBytes: w * 4, bounds: e, format: .RGBA8, colorSpace: CGColorSpaceCreateDeviceRGB())
    var x0 = w, x1 = -1, y0 = h, y1 = -1
    for y in 0..<h { for x in 0..<w where px[(y * w + x) * 4 + 3] > 24 { x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y) } }
    if x1 < 0 { fail("An empty cutout") }
    return CGRect(x: e.minX + CGFloat(x0), y: e.maxY - CGFloat(y1 + 1), width: CGFloat(x1 - x0 + 1), height: CGFloat(y1 - y0 + 1))
}

try FileManager.default.createDirectory(atPath: plain[1], withIntermediateDirectories: true)

var faces: [String: CGRect] = [:], sizes: [String: CGSize] = [:]   // the face in each written picture, 0 to 1, and the picture's size
for (n, name) in names.enumerated() where name != "-" {
    let c = n % cols, r = n / cols, h = H / CGFloat(grid[1])
    let panel = CGRect(x: edges[c], y: H - CGFloat(r + 1) * h, width: edges[c + 1] - edges[c], height: h).integral
    guard let img = ctx.createCGImage(sheet, from: panel) else { fail("Cannot cut panel \(n + 1)") }
    let find = VNGenerateForegroundInstanceMaskRequest(), run = VNImageRequestHandler(cgImage: img)
    try run.perform([find])
    guard let seen = find.results?.first, !seen.allInstances.isEmpty else { fail("Nobody found in panel \(n + 1) (\(name))") }
    var cut = CIImage(cvPixelBuffer: try seen.generateMaskedImage(ofInstances: seen.allInstances, from: run, croppedToInstancesExtent: false))
    // take a pixel off the edge, where the sheet's backdrop shines through
    cut = cut.applyingFilter("CIBlendWithAlphaMask", parameters: [kCIInputBackgroundImageKey: CIImage.empty(), kCIInputMaskImageKey: cut.applyingFilter("CIMorphologyMinimum", parameters: [kCIInputRadiusKey: 1.5])]).cropped(to: cut.extent)
    if name.hasPrefix("face") {   // a portrait goes on a head: keep what is above the chin, with a round jaw line
        let look = VNDetectFaceRectanglesRequest(); try run.perform([look])
        guard let f = look.results?.max(by: { $0.boundingBox.width < $1.boundingBox.width })?.boundingBox else { fail("No face found in panel \(n + 1)") }
        let e = cut.extent, chin = e.minY + (f.minY + f.height * 0.05) * e.height, eyes = e.minY + (f.minY + f.height * 0.55) * e.height, mid = e.minX + f.midX * e.width, wide = f.width * e.width * 1.15, jaw = f.width * e.width * 0.88
        let path = CGMutablePath(); path.move(to: CGPoint(x: mid - wide, y: e.maxY)); path.addLine(to: CGPoint(x: mid - wide, y: eyes)); path.addLine(to: CGPoint(x: mid - jaw, y: eyes))
        path.addCurve(to: CGPoint(x: mid + jaw, y: eyes), control1: CGPoint(x: mid - jaw * 0.8, y: chin - (eyes - chin) / 3), control2: CGPoint(x: mid + jaw * 0.8, y: chin - (eyes - chin) / 3))
        path.addLine(to: CGPoint(x: mid + wide, y: eyes)); path.addLine(to: CGPoint(x: mid + wide, y: e.maxY)); path.closeSubpath()
        let g = CGContext(data: nil, width: Int(e.width), height: Int(e.height), bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: 0)!
        g.setFillColor(gray: 1, alpha: 1); g.addPath(path); g.fillPath()
        cut = cut.applyingFilter("CIBlendWithMask", parameters: [kCIInputBackgroundImageKey: CIImage.empty(), kCIInputMaskImageKey: CIImage(cgImage: g.makeImage()!).clampedToExtent().applyingGaussianBlur(sigma: Double(f.width * e.width) * 0.025).cropped(to: e)]).cropped(to: e)
    }
    cut = cut.cropped(to: try solid(cut))
    let k = min(1, tall / cut.extent.height)
    let small = cut.applyingFilter("CILanczosScaleTransform", parameters: [kCIInputScaleKey: k])
    guard let out = ctx.createCGImage(small, from: small.extent.integral), let png = NSBitmapImageRep(cgImage: out).representation(using: .png, properties: [:]) else { fail("Cannot write \(name)") }
    try png.write(to: URL(fileURLWithPath: "\(plain[1])/\(name).png"))
    // a view whose picture runs off its panel's bottom is cut short: the figure needs `from` for it
    let short = cut.extent.height >= 0 && seen.allInstances.count > 0 && { () -> Bool in
        guard let m = try? seen.generateScaledMaskForImage(forInstances: seen.allInstances, from: run) else { return false }
        CVPixelBufferLockBaseAddress(m, .readOnly); defer { CVPixelBufferUnlockBaseAddress(m, .readOnly) }
        let w = CVPixelBufferGetWidth(m), y = CVPixelBufferGetHeight(m) - 3, row = CVPixelBufferGetBytesPerRow(m)
        let p = CVPixelBufferGetBaseAddress(m)!.advanced(by: y * row).assumingMemoryBound(to: Float32.self)
        return (0..<w).contains { p[$0] > 0.5 } }()
    sizes[name] = CGSize(width: out.width, height: out.height)
    let see = VNDetectFaceRectanglesRequest(); try run.perform([see])
    if let f = see.results?.max(by: { $0.boundingBox.width < $1.boundingBox.width })?.boundingBox {
        let e = cut.extent, pw = panel.width, ph = panel.height
        faces[name] = CGRect(x: (f.minX * pw - e.minX) / e.width, y: (f.minY * ph - e.minY) / e.height, width: f.width * pw / e.width, height: f.height * ph / e.height)
    }
    print("\(name).png  \(out.width)x\(out.height)\(short && !name.hasPrefix("face") ? "  cut off at the bottom of its panel" : "")")
}

let at = (opt["as"] ?? plain[1]) + "/", body = names.filter { $0 != "-" && !$0.hasPrefix("face") }
var close: [String: Any] = [:]
for (view, face) in [("front", "face"), ("front_left", "face_left"), ("front_right", "face_right")] {
    guard let b = faces[view], let f = faces[face], let bs = sizes[view], let fs = sizes[face] else { continue }
    // the same face in both pictures says where the portrait sits on the body: center x, center y (from the feet), width
    let w = b.width / f.width, h = w * bs.width * fs.height / fs.width / bs.height
    let r = { (v: CGFloat) in Double((v * 10000).rounded() / 10000) }
    close[view] = ["src": at + face + ".png", "at": [r(b.midX + (0.5 - f.midX) * w), r(b.midY + (0.5 - f.midY) * h), r(w)]]
}
var cutout: [String: Any] = Dictionary(uniqueKeysWithValues: body.map { ($0, at + $0 + ".png") })
if !close.isEmpty { cutout["close"] = close }
try JSONSerialization.data(withJSONObject: cutout, options: [.prettyPrinted, .sortedKeys, .withoutEscapingSlashes]).write(to: URL(fileURLWithPath: plain[1] + "/cutout.json"))
