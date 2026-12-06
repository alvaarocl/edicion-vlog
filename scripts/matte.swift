// Máscara de persona por fotograma con Apple Vision (VNGeneratePersonSegmentationRequest).
// Uso: matte VIDEO DESDE_S DURACION_S ANCHO ALTO > mascara.gray   (bytes crudos, 1 byte/píxel, ANCHO×ALTO por frame)
// Compilar: swiftc -O matte.swift -o matte
import AVFoundation
import CoreImage
import Foundation
import Vision

let a = CommandLine.arguments
guard a.count == 6, let desde = Double(a[2]), let dur = Double(a[3]), let W = Int(a[4]), let H = Int(a[5]) else {
    FileHandle.standardError.write("uso: matte VIDEO DESDE DURACION ANCHO ALTO\n".data(using: .utf8)!); exit(2)
}
let asset = AVURLAsset(url: URL(fileURLWithPath: a[1]))
let sem = DispatchSemaphore(value: 0)
var track: AVAssetTrack?
Task { track = try? await asset.loadTracks(withMediaType: .video).first; sem.signal() }
sem.wait()
guard let vt = track, let reader = try? AVAssetReader(asset: asset) else { exit(1) }
reader.timeRange = CMTimeRange(start: CMTime(seconds: desde, preferredTimescale: 600),
                               duration: CMTime(seconds: dur, preferredTimescale: 600))
let out = AVAssetReaderTrackOutput(track: vt, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
out.alwaysCopiesSampleData = false
reader.add(out)
reader.startReading()
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
let ctx = CIContext(options: [.workingColorSpace: NSNull()])
var buf = [UInt8](repeating: 0, count: W * H)
let stdout = FileHandle.standardOutput
while let sb = out.copyNextSampleBuffer() {
    guard let pb = CMSampleBufferGetImageBuffer(sb) else { continue }
    let h = VNImageRequestHandler(cvPixelBuffer: pb, options: [:])
    try? h.perform([req])
    if let m = req.results?.first?.pixelBuffer {
        var ci = CIImage(cvPixelBuffer: m)
        ci = ci.transformed(by: CGAffineTransform(scaleX: CGFloat(W) / ci.extent.width, y: CGFloat(H) / ci.extent.height))
        ctx.render(ci, toBitmap: &buf, rowBytes: W, bounds: CGRect(x: 0, y: 0, width: W, height: H),
                   format: .L8, colorSpace: nil)
    } else {
        buf = [UInt8](repeating: 0, count: W * H)
    }
    stdout.write(Data(buf))
}
