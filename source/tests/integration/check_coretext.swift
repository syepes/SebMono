// Validate each file directly. No system or user font registration.
import CoreText
import Foundation

let root = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
let enumerator = FileManager.default.enumerator(at: root, includingPropertiesForKeys: nil)!
var families = [String: Set<String>]()
var names = Set<String>()
for case let url as URL in enumerator where url.pathExtension == "ttf" {
    let source = CGDataProvider(url: url as CFURL)!
    let graphics = CGFont(source)!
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
