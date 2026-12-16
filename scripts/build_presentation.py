"""Generate a 14-slide portfolio deck using genuine captured application screenshots."""
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'presentation'/'AI_Autonomous_Navigation_System.pptx'
DARK=RGBColor(16,28,44); NAVY=RGBColor(20,38,57); PANEL=RGBColor(25,45,64); TEAL=RGBColor(39,190,151); MINT=RGBColor(202,244,231); WHITE=RGBColor(247,250,252); MUTED=RGBColor(168,184,199); INK=RGBColor(25,42,59); GRAY=RGBColor(103,120,137); PALE=RGBColor(241,246,247); LINE=RGBColor(222,232,234); AMBER=RGBColor(238,174,81)
prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
blank=prs.slide_layouts[6]
def rect(slide,x,y,w,h,fill,rounding=True,line=None):
 shape=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounding else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
 shape.fill.solid();shape.fill.fore_color.rgb=fill;shape.line.fill.background() if line is None else None
 if line:shape.line.color.rgb=line
 if rounding:
  try:shape.adjustments[0]=0.12
  except:pass
 return shape
def txt(slide,text,x,y,w,h,size=16,color=INK,bold=False,font='Aptos',align=None,valign=MSO_ANCHOR.TOP):
 box=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=box.text_frame;tf.clear();tf.word_wrap=True;tf.margin_left=Pt(0);tf.margin_right=Pt(0);tf.margin_top=Pt(0);tf.margin_bottom=Pt(0);tf.vertical_anchor=valign
 for i,line in enumerate(str(text).split('\n')):
  p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.text=line;p.font.name=font;p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=color
  if align is not None:p.alignment=align
 return box
def base(dark=True,kicker='AI-BASED AUTONOMOUS NAVIGATION SYSTEM'):
 s=prs.slides.add_slide(blank);s.background.fill.solid();s.background.fill.fore_color.rgb=DARK if dark else PALE
 if kicker:txt(s,kicker,0.65,0.35,10,0.22,9,TEAL if dark else RGBColor(22,146,117),True)
 # persistent deck footer
 txt(s,'Developed by Mohammad Tashfeen',9.2,7.14,3.45,0.16,8,MUTED if dark else GRAY,False,align=PP_ALIGN.RIGHT)
 rect(s,0.65,7.07,0.43,0.04,TEAL,False)
 return s
def title(s,heading,sub=None,dark=True):
 txt(s,heading,0.65,0.68,11.95,0.72,29,WHITE if dark else INK,True,'Aptos Display')
 if sub:txt(s,sub,0.67,1.45,11.6,0.53,12,MUTED if dark else GRAY)
def card(s,x,y,w,h,heading,body,dark=True,accent=TEAL,hs=15,bs=11):
 rect(s,x,y,w,h,PANEL if dark else RGBColor(255,255,255))
 rect(s,x,y,0.06,h,accent,False)
 txt(s,heading,x+0.22,y+0.19,w-0.42,0.33,hs,WHITE if dark else INK,True)
 txt(s,body,x+0.22,y+0.63,w-0.42,h-0.78,bs,MUTED if dark else GRAY)
def image_fit(s,path,x,y,w,h):
 path=Path(path)
 if not path.exists():return
 rect(s,x,y,w,h,RGBColor(255,255,255),True)
 with Image.open(path) as im:iw,ih=im.size
 scale=min((w-0.12)/iw,(h-0.12)/ih);pw,ph=iw*scale,ih*scale
 s.shapes.add_picture(str(path),Inches(x+(w-pw)/2),Inches(y+(h-ph)/2),width=Inches(pw),height=Inches(ph))
def tag(s,label,x,y,w,dark=True):
 rect(s,x,y,w,0.34,PANEL if dark else RGBColor(255,255,255))
 txt(s,label,x+0.08,y+0.08,w-0.16,0.18,9,MINT if dark else INK,True,align=PP_ALIGN.CENTER)

# 1 Cover
s=base(True,'PROJECT PRESENTATION · VIRTUAL ROBOTICS')
rect(s,0.68,1.12,0.82,0.82,TEAL,True);txt(s,'N',0.68,1.26,0.82,0.38,28,DARK,True,'Aptos Display',PP_ALIGN.CENTER,MSO_ANCHOR.MIDDLE)
txt(s,'AI-Based\nAutonomous Navigation\nSystem',0.68,2.15,8.25,2.12,34,WHITE,True,'Aptos Display')
txt(s,'An interactive grid-navigation demonstrator with Python A*, cell-by-cell movement, dynamic replanning and optional OpenCV image segmentation.',0.72,4.55,7.25,0.86,16,MUTED)
tag(s,'PYTHON A*',0.72,5.75,1.35);tag(s,'2D CANVAS SIMULATION',2.19,5.75,2.2);tag(s,'OPTIONAL OPENCV',4.55,5.75,1.85)
image_fit(s,ROOT/'screenshots/09_AStar_Path_Planning.png',8.45,1.08,4.18,4.98)
txt(s,'Developed by Mohammad Tashfeen',0.72,6.62,5.5,0.3,13,TEAL,True)
# 2 overview
s=base(True);title(s,'A navigation loop you can inspect','A working, local-first demonstration rather than a static route illustration.')
card(s,.68,2.12,3.85,2.25,'Environment','Editable 24 × 16 occupancy grid, start and destination markers, static and injected obstacles.',True)
card(s,4.73,2.12,3.85,2.25,'Planning','Python A* calculates a shortest four-connected path and returns the explored cells and planning duration.',True,RGBColor(103,128,238))
card(s,8.78,2.12,3.85,2.25,'Control','A virtual agent advances one cell per tick, checks occupied cells and safely replans when the map changes.',True,AMBER)
txt(s,'No robot hardware · no GPU · no pretrained model weights · no external identity/email service required',.72,5.18,11.8,.47,17,WHITE,True)
txt(s,'The optional Vision Lab is classical OpenCV segmentation. It proposes dark regions; it does not claim semantic object recognition.',.72,5.95,11.8,.46,12,MUTED)
# 3 problem and scope
s=base(False);title(s,'Problem framing & project objectives','Demonstrate the autonomous navigation workflow without confusing simulation with road-ready autonomy.',False)
card(s,.68,2.06,5.87,3.92,'Navigation problem','A manually specified route is not enough when obstacles block a corridor. The agent needs a map, valid endpoints, route search, incremental control, obstacle checks and a stop/replan response.\n\nThis demo makes those decisions visible and testable on a bounded occupancy grid.',False)
card(s,6.8,2.06,5.87,3.92,'Objectives implemented','01  Build a virtual environment\n02  Represent occupied / free cells\n03  Plan a shortest collision-free route\n04  Move the virtual robot incrementally\n05  Replan around a dynamic blockage\n06  Measure navigation and test edge cases',False,RGBColor(103,128,238))
#4 workflow
s=base(True);title(s,'System workflow','Map input → occupancy/perception → route decision → virtual motion → measured result.')
steps=[('01','World map','Grid, start, goal, occupied cells'),('02','Perception','Simulated occupancy; optional image segmentation'),('03','A* planning','Open queue, costs, heuristic, path'),('04','Control','One-cell ticks and pre-entry checks'),('05','Feedback','Replan or halt; record actual metrics')]
for i,(n,h,b) in enumerate(steps):
 x=.7+i*2.52;rect(s,x,2.75,2.12,2.13,PANEL);txt(s,n,x+.18,2.95,.6,.28,13,TEAL,True);txt(s,h,x+.18,3.38,1.76,.34,15,WHITE,True);txt(s,b,x+.18,3.86,1.74,.72,10,MUTED)
 if i<4:txt(s,'→',x+2.18,3.52,.31,.3,18,TEAL,True,align=PP_ALIGN.CENTER)
rect(s,.72,5.45,11.93,.58,RGBColor(24,54,65));txt(s,'Important boundary: the map is supplied by the simulation; no localization, SLAM or physical sensor fusion is claimed.',.93,5.63,11.5,.23,12,MINT,True,align=PP_ALIGN.CENTER)
#5 architecture
s=base(True);title(s,'Modular architecture','Same-origin web UI, Python route API, optional image-analysis route and local SQLite demo identity.')
labels=[('FRONTEND','Canvas · pages · controls'),('PYTHON API','Validation · JSON endpoints'),('A* ENGINE','Search · path · explored set'),('CONTROLLER','Step · collision check · replan')]
for i,(h,b) in enumerate(labels):
 x=.72+i*3.12;card(s,x,2.3,2.68,1.48,h,b,True,TEAL if i%2==0 else RGBColor(103,128,238),13,10)
 if i<3:txt(s,'→',x+2.76,2.83,.3,.25,18,TEAL,True,align=PP_ALIGN.CENTER)
card(s,.72,4.42,5.7,1.4,'Optional perception','OpenCV threshold + morphology + contours → dark-region proposals, not semantic classes.',True,AMBER,12,10)
card(s,6.68,4.42,5.7,1.4,'Persistence','Local SQLite scrypt-hashed demo accounts; browser-local run history/CSV analytics.',True,RGBColor(103,128,238),12,10)
#6 stack
s=base(False);title(s,'Three approaches considered','One practical primary stack was selected after comparing project complexity with the available environment.',False)
for i,(h,b,foot) in enumerate([('A · Selected','Python A* + custom Canvas simulation + standard-library API; optional OpenCV.','Beginner-friendly · CPU only · lowest install friction'),('B · Intermediate','OpenCV + a compatible pretrained detector + camera/image pipeline.','Moderate complexity · model distribution/inference required'),('C · Advanced','ROS 2 plus one simulator: Gazebo, CARLA or Webots.','Advanced · integration + heavier graphics/runtime')]):
 x=.68+i*4.08;card(s,x,2.0,3.83,3.35,h,b+'\n\n'+foot,False,TEAL if i==0 else RGBColor(103,128,238) if i==1 else AMBER,15,12)
txt(s,'Selected simulator: custom browser Canvas 2D. Pygame, ROS 2, CARLA, Gazebo and Webots were evaluated but not installed or claimed as integrated.',.72,5.8,11.7,.58,12,GRAY,True)
#7 algorithm
s=base(True);title(s,'A* path planning','A genuine shortest-path search on a uniform-cost, four-connected grid.')
card(s,.72,2.0,5.15,3.85,'Search mechanics','f(n) = g(n) + h(n)\n\ng(n): moves from start.\nh(n): Manhattan distance to goal.\n\nA heap-backed frontier prioritizes low f-cost; predecessors reconstruct the final path. Stale queue entries are skipped and expanded nodes are counted.',True,TEAL,15,12)
card(s,6.15,2.0,2.85,3.85,'Valid outcomes','✓ shortest free route\n✓ explored-cell set\n✓ planning duration\n✓ start equals goal\n✓ blocked endpoint\n✓ invalid bounds\n✓ unreachable goal',True,RGBColor(103,128,238),14,11)
card(s,9.23,2.0,3.36,3.85,'Movement model','Four cardinal moves, cost 1 each. Manhattan heuristic is admissible for this grid. Diagonal moves and corner-cutting are intentionally not used.',True,AMBER,14,11)
#8 simulator screenshot
s=base(False);title(s,'The virtual environment','An editable map displays occupied cells, explored nodes, route, start, goal and robot position.',False)
image_fit(s,ROOT/'screenshots/09_AStar_Path_Planning.png',.68,1.83,8.15,4.78)
card(s,9.13,2.05,3.48,1.55,'Map','24 × 16 grid; discrete integer coordinates and bounded cells.',False,TEAL,13,10)
card(s,9.13,3.83,3.48,1.55,'Input','Select a start/goal or place/erase obstacles using map tools.',False,RGBColor(103,128,238),13,10)
#9 movement
s=base(True);title(s,'Movement and dynamic replanning','Inject an obstacle into a moving route; the controller searches again before the next step.')
image_fit(s,ROOT/'screenshots/11_Obstacle_Avoidance.png',.68,1.83,8.3,4.78)
card(s,9.25,2.18,3.35,1.54,'Pre-entry check','The next cell is checked against the current occupied set before movement.',True,TEAL,13,10)
card(s,9.25,3.95,3.35,1.8,'Safe failure','A valid alternate route continues. An unreachable goal produces a stop instead of crossing the blockage.',True,AMBER,13,10)
#10 cv
s=base(False);title(s,'Optional computer-vision lab','Real OpenCV processing with carefully bounded claims.',False)
image_fit(s,ROOT/'screenshots/14_Computer_Vision.png',.68,1.8,7.05,4.82)
card(s,8.05,1.95,4.5,1.35,'Implemented','Grayscale intensity threshold → morphological opening → connected contours → bounding boxes.',False,TEAL,13,10)
card(s,8.05,3.54,4.5,1.55,'Not implemented','No YOLO, trained weights, semantic labels, confidence values, depth, lane detection or webcam capture.',False,AMBER,13,10)
card(s,8.05,5.32,4.5,1.1,'Optional dependency','Core navigation works without OpenCV. Install the optional vision requirements to enable uploads.',False,RGBColor(103,128,238),12,9)
#11 measurements
s=base(True);title(s,'Measured navigation results','The report page derives metrics from an actual local run history rather than filled-in sample values.')
image_fit(s,ROOT/'screenshots/13_Analytics.png',.68,1.83,8.1,4.8)
card(s,9.03,2.02,3.58,3.8,'Metrics collected','• Path length (grid moves)\n• Unique explored cells\n• A* planning duration\n• Navigation elapsed time\n• Dynamic replans\n• Blocked-entry collisions\n• Destination arrival\n\nHistory is local to the browser session.',True,TEAL,14,11)
#12 QA
s=base(False);title(s,'Testing and validation','Automated tests and browser checks were run against the actual implementation.',False)
card(s,.68,2.05,3.82,2.42,'22 automated tests','Planner, controller, HTTP API, account lifecycle and OpenCV segmentation tests passed in the available Python 3.13.18 sandbox.',False,TEAL,15,11)
card(s,4.75,2.05,3.82,2.42,'Browser end-to-end','Guest access, route planning, map edits, movement, replanning, arrival, Vision Lab, local signup/login/logout and mobile layout were exercised.',False,RGBColor(103,128,238),15,11)
card(s,8.82,2.05,3.82,2.42,'Safety checks','Routes exclude occupied cells; blocked next steps trigger planning; unreachable scenarios stop; tested dynamic runs had zero collision entries.',False,AMBER,15,11)
txt(s,'Environment caveat: Windows + Python 3.12.10 was requested but not available in the Linux build sandbox; Windows launcher is prepared, not natively tested.',.76,5.2,11.7,.8,12,GRAY,True)
#13 security limitations
s=base(True);title(s,'Authentication, deployment & boundaries','A local portfolio/demo account flow—not a production identity platform.')
card(s,.72,2.05,3.75,3.3,'Local demo accounts','Salted scrypt password hashes; random local session cookies; SQLite persistence; guest access without registration.',True,TEAL,14,11)
card(s,4.78,2.05,3.75,3.3,'External providers','Google OAuth and email delivery/verification are not operational: no provider credentials or callback/email service were available.',True,AMBER,14,11)
card(s,8.84,2.05,3.75,3.3,'Not a real vehicle','No physical hardware, camera sensor, actuator, real-time localization, traffic rules, SLAM or safety certification.',True,RGBColor(103,128,238),14,11)
txt(s,'Before public hosting: replace the development server, add HTTPS-secure sessions, CSRF/rate-limit controls, production database, secrets management, monitoring and tested provider flows.',.76,5.86,11.7,.6,12,MUTED)
#14 future and credit
s=base(True,'PORTFOLIO HANDOFF');title(s,'A reliable foundation for future robotics work','Developed by Mohammad Tashfeen')
card(s,.72,2.05,5.75,3.34,'Next engineering steps','1  Calibrated camera-to-grid obstacle extraction\n2  Lightweight pretrained detector with documented weights\n3  ROS 2 pose/occupancy adapter\n4  Gazebo, Webots or CARLA bridge\n5  SLAM / LiDAR / multi-agent simulation\n6  Production authentication and managed data',True,TEAL,15,12)
image_fit(s,ROOT/'screenshots/01_Homepage.png',7.05,1.95,5.55,3.35)
txt(s,'GitHub-ready project structure · automated tests · genuine application screenshots · PowerPoint portfolio deck',.76,6.05,11.5,.35,12,MUTED,True)
prs.save(OUT)
print(f'Created {OUT} ({OUT.stat().st_size:,} bytes, {len(prs.slides)} slides)')
