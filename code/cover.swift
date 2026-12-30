import AppKit
let image=NSImage(size:NSSize(width:1200,height:630))
image.lockFocus()
func rgb(_ r:CGFloat,_ g:CGFloat,_ b:CGFloat)->NSColor{NSColor(calibratedRed:r,green:g,blue:b,alpha:1)}
func rect(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ c:NSColor){c.setFill();NSBezierPath(rect:NSRect(x:x,y:y,width:w,height:h)).fill()}
func label(_ text:String,_ x:CGFloat,_ y:CGFloat,_ size:CGFloat,_ color:NSColor,_ serif:Bool=false){(text as NSString).draw(at:NSPoint(x:x,y:y),withAttributes:[.font:serif ? NSFont(name:"Georgia-Bold",size:size)! : NSFont.boldSystemFont(ofSize:size),.foregroundColor:color])}
let cream=rgb(1,0.96,0.87),gold=rgb(0.9,0.77,0.53),green=rgb(0.075,0.17,0.145)
rect(0,0,1200,630,green);rect(0,620,1200,10,gold)
label("CRICKETDREAM RESEARCH  /  IPL 2013–26",65,565,25,gold)
label("Sanju Samson’s fastest season",65,465,53,cream,true)
label("was not his biggest edge.",65,395,53,cream,true)
rect(65,170,510,170,rgb(0.16,0.3,0.25));rect(625,170,510,170,rgb(0.30,0.16,0.20))
label("2020   +39.0",90,238,61,cream,true);label("2026    −6.3",650,238,61,cream,true)
label("STRIKE-RATE POINTS VS PEERS",90,190,20,gold);label("SAME SEASON, PHASE, ROLE",650,190,20,gold)
label("5,181 CAREER RUNS   •   14 SEASONS   •   ORIGINAL MODEL",65,96,27,cream)
label("cricketdream.in/research",65,38,24,gold)
image.unlockFocus()
let bmp=NSBitmapImageRep(data:image.tiffRepresentation!)!
try bmp.representation(using:.jpeg,properties:[.compressionFactor:0.92])!.write(to:URL(fileURLWithPath:CommandLine.arguments[1]))
