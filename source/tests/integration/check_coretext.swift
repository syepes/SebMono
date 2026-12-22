// Validate each file directly. No system or user font registration.
import CoreText
import Foundation

// Optional second directory contains the pre-change release.
let reference = CommandLine.arguments.count > 2
    ? URL(fileURLWithPath: CommandLine.arguments[2], isDirectory: true) : nil

func lineBreaks(_ graphics: CGFont, size: CGFloat, width: Double) -> [Int] {
    let font = CTFontCreateWithGraphicsFont(graphics, size, nil, nil)
    let paragraph = String(repeating: "Observability across services, components and alerts. 0OQ 1Il rn m -> != é ", count: 4)
    let text = NSAttributedString(string: paragraph, attributes: [
        NSAttributedString.Key(kCTFontAttributeName as String): font
    ])
    let typesetter = CTTypesetterCreateWithAttributedString(text)
    var breaks = [Int]()
    var start = 0
    while start < text.length {
        let count = CTTypesetterSuggestLineBreak(typesetter, start, width)
        precondition(count > 0)
        start += count
        breaks.append(start)
    }
    return breaks
}

let root = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
let enumerator = FileManager.default.enumerator(at: root, includingPropertiesForKeys: nil)!
var families = [String: Set<String>]()
var names = Set<String>()
for case let url as URL in enumerator where url.pathExtension == "ttf" {
    let source = CGDataProvider(url: url as CFURL)!
    let graphics = CGFont(source)!
    if let reference {
        let original = reference.appendingPathComponent(url.deletingLastPathComponent().lastPathComponent)
            .appendingPathComponent(url.lastPathComponent)
        let previous = CGFont(CGDataProvider(url: original as CFURL)!)!
        for size: CGFloat in [12, 14, 16, 18] {
            for width: Double in [480, 960] {
                let before = lineBreaks(previous, size: size, width: width)
                let after = lineBreaks(graphics, size: size, width: width)
                precondition(before == after, "Wrap changed for \(url.lastPathComponent) at \(size) and \(width)")
            }
        }
    }
    let font = CTFontCreateWithGraphicsFont(graphics, 13, nil, nil)
    let name = CTFontCopyPostScriptName(font) as String
    precondition(name == url.deletingPathExtension().lastPathComponent)
    precondition(names.insert(name).inserted)
    let family = CTFontCopyFamilyName(font) as String
    let style = CTFontCopyName(font, kCTFontStyleNameKey)! as String
    families[family, default: []].insert(style)
    let sample = Array("O0lI1@,.:;&│└─".utf16)
    var glyphs = [CGGlyph](repeating: 0, count: sample.count)
    precondition(CTFontGetGlyphsForCharacters(font, sample, &glyphs, sample.count))
    var sizes = [CGSize](repeating: .zero, count: glyphs.count)
    CTFontGetAdvancesForGlyphs(font, .horizontal, glyphs, &sizes, glyphs.count)
    precondition(sizes.allSatisfy { abs($0.width - sizes[0].width) < 0.001 })
}
for family in families.keys.sorted() {
    print(family, families[family]!.count, "styles")
}
guard families.count == 5 && families.values.allSatisfy({ $0.count == 16 }) else {
    print("Unexpected Core Text grouping")
    exit(1)
}
