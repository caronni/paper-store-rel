"""reader_template.py -- the ONE source of the typed stage-2 reader b.py
(since 2026-11-06, step B of the landing plan in
bootstrap/STAGE2-REVAMP-2026-11-05.md; the pattern of
bootstrap/stage1/template.py, ruling 43).  Until 2026-11-05 the typed text
reader_lite_v1.py was the source and this template was re-marked from it;
now the template is the source and both forms are generated from it.

TEMPLATE is b.py's typed region -- the text between the lines
'# BEGIN READER' and '# END READER', as stage1/make_typed.py's region()
cuts it -- in its typed layout, every line break and space, with every
name the reader binds written as a ROLE: a capitalised token for one
binding of one scope.  A comprehension is a scope of its own, so one letter
bound in two scopes is two roles; within one scope, a letter that serves
two purposes one after the other is two roles as well (splits(), which
lists them with their letters at run time).  The splits came with land D's
fold of 2026-11-06 and its second round of searches (landD2, the same day);
on 2026-11-08 they are, in role names: in Bulls, Bulls_Col then Bulls_X
(the comb's column, then the centre's x); in Walk, Walk_Key then Walk_Read
(the cell key, then the read); in Read, Read_Block then Read_Bits (the
block, then its bits), Read_Thr then Read_Flip and Read_Cand (the
threshold, then the flip index and the candidate) and Read_Sorted then
Read_Dx (the sorted timing greys, then the module's dx); in Grey,
Grey_Block then Grey_X (the block, then the point's x); Pose_Best and
Pose_Tie, and Fit_Best and Fit_Tie (the score and the tie key of one
max() unpack); and at module level Height then Product (the frame height,
re-used by the reconstruction's product), Modulus then Left_Out (the
product loop's modulus, then the guard's left-out one) and Pixels then
Primer (the frame's pixels, then b.py's bytes, the primer of the close;
since 2026-11-07, until then Primer shared the letter of the frame's pose,
Posed).  Since landD3/apply (round 3's short form, 2026-11-06) the CRT is
one sum with pow(Product//Crt_M,-1,Crt_M), the extended Euclid and its two
splits gone.  This prose and ROLE_TABLE's group headers name roles, not
letters (since 2026-11-08, card 19 of
bootstrap/PIPELINE-REVIEW-2026-11-08.md), so a landing that re-letters the
reader leaves them true; ROLE_TABLE gives the letters, and splits() which
of them a landing makes or undoes.
The block from '#--- shared with the loader (not typed) ---' to
'#--- end shared ---' is a.py's decoder d, verbatim: not typed, not renamed
(count_reader.py and make_typed.py drop it; it is in the file only so that
the file runs on its own).  ROLE_TABLE gives every role its letter of
record (the typed text's name) and a long name.

Two texts are derived from TEMPLATE and nothing else is a source:
  - the typed text, rename(TEMPLATE, LETTERS), a token rename byte for byte,
    written into reader_lite_v1.py between its markers by
    gen_reader_lite.py (the file is generated and committed; --check);
  - the long form reader_long_v1.py (gen_reader_long.py): rename(TEMPLATE,
    LONG_NAMES) laid out by the ast, with comments; its ast, every long name
    mapped back to its role, must equal the template's.
The free names of the typed text are d (a.py's decoder), S2 (the token the
build replaces by the bound of the slice of b.py's own text that b.py
writes in front of c.py: everything before its top-level code; card 5.3 of
bootstrap/STAGE3-REVAMP-2026-11-03.md), builtins and methods.

check_bindings() proves that the roles are the typed program's bindings:
every occurrence of a role resolves, in the typed text, to the scope the
role is bound in, and every other name is free.  check_splits() proves that
each letter split into two roles within one scope can be two variables: no
load of one role can see a value stored under the other, path by path, and
a module-level role read inside a function is seen by every module-level
call that reaches the read.  check_long_names() proves the long names
distinct, none a keyword, a builtin, d, S2, a method name of the text or a
name of the shared block.  Together: the long form is the typed program
with its variables renamed.  test_reader_identity.py runs all of it.
"""
import ast
import builtins
import io
import keyword
import os
import re
import tokenize

HERE = os.path.dirname(os.path.abspath(__file__))
READER = os.path.join(HERE, 'reader_lite_v1.py')
BEGIN, END = '# BEGIN READER', '# END READER'
SHARED_BEGIN = '#--- shared with the loader (not typed) ---'
SHARED_END = '#--- end shared ---'
FREE = frozenset(('d', 'S2'))           # the free names beside builtins

TEMPLATE = """#--- shared with the loader (not typed) ---
def d(y,r,o=(0,1,2,3,4,6)):
 m,s,u,i=len(r),0,{},0
 while(x:=i%8)|y:
  z=[u.setdefault((s&(1<<8*q+x)-1,x),[0,0])for q in o]
  g=[2+sum(c[y]<<q+(c[~y]<1)for(q,c)in enumerate(z))for y in[0,1]]
  if m>i//8:h=r[i//8]>>7-x&1
  else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h
  for c in z:c[h]+=4;c[h-1]=min(c[h-1]//9+7,c[h-1])
  s+=s+h;i+=1
 return s.to_bytes(i//8)[m:]
#--- end shared ---
Done,Residues=0,{}
def Pose():
 Pose_Thr=min(Pixels[::97])+max(Pixels[::97])>>1
 Pose_Bulls=Bulls(Pixels.translate(bytes(Pose_Thr>Pose_G for Pose_G in range(256))))
 Pose_Best,Pose_Tie,Pose_Rot,Pose_Turns=max((sum(abs(Score(Axes(Pose_Cx,Pose_Cy,Pose_Cp,Pose_Tr,Pose_Tt)))for Pose_Ck,Pose_Cx,Pose_Cy,Pose_Cp in Pose_Bulls),-abs(Pose_Tr)
  ,Pose_Tr,Pose_Tt)for Pose_Tr in range(-640,641,64)for Pose_Tt in range(4))
 return Pose_Bulls[0][3]if Pose_Bulls else 0,[Pose_Seed+[Score(Pose_Seed)<0,((Pose_X,Pose_Y),0,0)]
 for Pose_Hits,Pose_X,Pose_Y,Pose_P in Pose_Bulls for Pose_Seed in[Axes(Pose_X,Pose_Y,Pose_P,Pose_Rot,Pose_Turns)]]
def Fit(Fit_Block,Fit_Pitch):
 Fit_Dx=Fit_Dy=0
 for Fit_Step in(Fit_Pitch>>5,Fit_Pitch>>6,Fit_Pitch>>7,Fit_Pitch>>8):
  Fit_Best,Fit_Tie,Fit_Dx,Fit_Dy=max((Score([Fit_Tx+Fit_Block[0],Fit_Block[1]+Fit_Ty]+Fit_Block[2:])*(1-Fit_Block[4]*2),-abs(Fit_Tx-Fit_Dx)-abs(Fit_Ty-Fit_Dy)
  ,Fit_Tx,Fit_Ty)for Fit_Tx in(Fit_Dx,Fit_Dx-Fit_Step,Fit_Step+Fit_Dx)for Fit_Ty in(Fit_Dy-Fit_Step,Fit_Step+Fit_Dy,Fit_Dy))
 Fit_Block[0]+=Fit_Dx
 Fit_Block[1]+=Fit_Dy
Cells=[(Cells_Dx,Cells_Dy)for Cells_Dy in range(-8,8)for Cells_Dx in range(-8,8)]
def Score(Score_Seed):
 return sum(Grey(Score_Seed,Score_Dx,Score_Dy)*(1-Score_K*2)for Score_Dx,Score_Dy,Score_K in Timing)
Rings=[(Rings_Dx,Rings_Dy,1&sum(Rings_Dx*Rings_Dx+Rings_Dy*Rings_Dy>Rings_I+Rings_I*Rings_I for Rings_I in range(7))<1)for Rings_Dx,Rings_Dy in Cells if Rings_Dx*Rings_Dx+Rings_Dy*Rings_Dy<57]
Timing=[(Timing_Dx,Timing_Dy,1&Timing_Dx+Timing_Dy)for Timing_Dy in range(-9,9)for Timing_Dx in range(-9,9)if{Timing_Dx,Timing_Dy}&{-9,8}]
def Read(Read_Block):
 Read_Grey={(Sample_Dx,Sample_Dy):
 Grey(Read_Block,Sample_Dx,Sample_Dy)for Sample_Dy in range(-9,9)for Sample_Dx in range(-9,9)}
 Read_Sorted=sorted(Read_Grey[Sample_Tx,Sample_Ty]
 for Sample_Tx,Sample_Ty,Sample_Tk in Timing)
 Read_Thr=Read_Sorted[8]+Read_Sorted[59]>>1
 Read_Bits=0
 for Read_Dx,Read_Dy in Cells:Read_Bits+=Read_Bits+(1<2*Read_Thr-6*Read_Grey[Read_Dx,Read_Dy]+Read_Grey[Read_Dx-1,Read_Dy]+Read_Grey[Read_Dx+1,Read_Dy]+Read_Grey[Read_Dx,Read_Dy+1]+Read_Grey[Read_Dx,Read_Dy-1])
 for Read_Flip in range(257):
  Read_Cand=1<<Read_Flip>>1^Read_Bits
  if Read_Cand%4294965721<1:return Read_Cand>>32
def Axes(Axes_X,Axes_Y,Axes_P,Axes_R,Axes_T):
 Axes_Cos=4096-(Axes_R*Axes_R>>13)
 for Axes_I in range(Axes_T):Axes_Cos,Axes_R=-Axes_R,Axes_Cos
 return[Axes_X,Axes_Y,[17*Axes_P*Axes_Cos>>16,17*Axes_P*Axes_R>>16],[-17*Axes_P*Axes_R>>16,17*Axes_P*Axes_Cos>>16]]
def Bulls(Bulls_Bits):
 Bulls_Found=[]
 for Bulls_Row in range(Height):
  for Bulls_C4,Bulls_Span in Combs(Bulls_Bits[Width*Bulls_Row:Width*Bulls_Row+Width]):
   Bulls_Col=2+Bulls_C4>>2
   if any(16*(abs(Bulls_Near[1]-4*Bulls_C4)+abs(Bulls_Near[2]-16*Bulls_Row))<6*Bulls_Near[3]
 for Bulls_Near in Bulls_Found):continue
   Bulls_Top,Bulls_End=max(0,Bulls_Row-2-Bulls_Span//2),min(Height,Bulls_Row+Bulls_Span//2+3)
   Bulls_Miss,Bulls_R4,Bulls_CSpan=min([(abs(Bulls_Cr-4*(Bulls_Row-Bulls_Top))
  ,Bulls_Cr,Bulls_Ct)for Bulls_Cr,Bulls_Ct in Combs(Bulls_Bits[Width*Bulls_Top+Bulls_Col:Width*Bulls_End:Width])]+[(Bulls_Span,0,0)])
   if Bulls_Span<6*Bulls_Miss:continue
   Bulls_P=16*(Bulls_Span+Bulls_CSpan)//3
   Bulls_X=4*Bulls_C4
   Bulls_Y=4*(4*Bulls_Top+Bulls_R4)
   if min(Bulls_X,Bulls_Y,16*Height-32-Bulls_Y,16*Width-32-Bulls_X)<Bulls_P>>1:continue
   Bulls_Hits=sum(Bulls_Rk==Bulls_Bits[(Bulls_Y+(Bulls_Ry*Bulls_P>>4)+8>>4)*Width+(Bulls_X+(Bulls_Rx*Bulls_P>>4)+8>>4)]
 for Bulls_Rx,Bulls_Ry,Bulls_Rk in Rings)
   if Bulls_Hits>132:Bulls_Found+=[(Bulls_Hits,Bulls_X,Bulls_Y,Bulls_P)]
 return Bulls_Found
def Walk(Walk_Pitch,Walk_Queue):
 Walk_Seen=[]
 Walk_Cell,Walk_Placed=5*Walk_Pitch>>4,{}
 for Walk_Block in Walk_Queue:
  Walk_Key=Walk_Block[0]//Walk_Cell,Walk_Block[1]//Walk_Cell
  if Walk_Key in Walk_Seen:continue
  Walk_Seen+=[Walk_Key]
  if min(Walk_Block[0],Walk_Block[1],16*Height-32-Walk_Block[1],16*Width-32-Walk_Block[0])<5*Walk_Pitch>>3:continue
  Walk_Seed,Walk_Row,Walk_Col=Walk_Block[5]
  Walk_Read=0
  if Walk_Row or Walk_Col:
   Fit(Walk_Block,Walk_Pitch)
   for Walk_Axis,Walk_Along in(2,Walk_Col),(3,Walk_Row):
    Walk_Sign=(Walk_Along>0)-(Walk_Along<0)
    Walk_Nbr=Walk_Placed.get((Walk_Seed,Walk_Row-Walk_Sign*(Walk_Axis>2),Walk_Col-Walk_Sign*(Walk_Axis<3)))
    if Walk_Nbr and Walk_Sign:Walk_Block[Walk_Axis]=[Walk_Sign*(Walk_Block[0]-Walk_Nbr[0]),Walk_Sign*(Walk_Block[1]-Walk_Nbr[1])]
   Walk_Read=Read(Walk_Block)
  if Walk_Read:Residues[2**208-Walk_Read//2**208]=Walk_Read%2**208
  if Walk_Read!=None:
   Walk_Placed[Walk_Seed,Walk_Row,Walk_Col]=Walk_Block
   Walk_Queue+=[[Walk_Block[0]+Walk_Sgn*Walk_Block[Walk_Dir][0],Walk_Block[1]+Walk_Sgn*Walk_Block[Walk_Dir][1],Walk_Block[2],Walk_Block[3],1-Walk_Block[4],(Walk_Seed,Walk_Row+Walk_Sgn*(Walk_Dir>2),Walk_Col+Walk_Sgn*(Walk_Dir<3))]
 for Walk_Dir in(2,3)for Walk_Sgn in(1,-1)]
def Combs(Combs_Line):
 Combs_Edges=[0]
 Combs_At=0
 while Combs_At>=0:
  Combs_At=Combs_Line.find(1-Combs_Line[Combs_At],Combs_At)
  Combs_Edges+=[Combs_At]
 Combs_Edges[-1]=len(Combs_Line)
 return[(Combs_Edges[Combs_Run+12]+Combs_Edges[Combs_Run+13]-2+Combs_First,Combs_Span)for Combs_Run in range(Combs_Line[0]+1,len(Combs_Edges)-14,2)for Combs_First,Combs_Span in[(Combs_Edges[Combs_Run+1]+Combs_Edges[Combs_Run],Combs_Edges[Combs_Run+12]+Combs_Edges[Combs_Run+13]-Combs_Edges[Combs_Run]-Combs_Edges[Combs_Run+1])]
   if Combs_Span>23 and Combs_Span<=96*min(Combs_Edges[Combs_Run+14]-Combs_Edges[Combs_Run+13],Combs_Edges[Combs_Run]-Combs_Edges[Combs_Run-1])
  and max(abs((Combs_Edges[Combs_Run+Combs_K+7]+Combs_Edges[Combs_Run+Combs_K+6]-Combs_First)*12-Combs_Span*(Combs_K+6))for Combs_K in(2,3,4,-2,5,-5,-4,-3))<=(3*Combs_Span+144)//10]
def Grey(Grey_Block,Grey_Dx,Grey_Dy):
 Grey_X,Grey_Y=Grey_Block[0]+(Grey_Block[2][0]*Grey_Dx+Grey_Block[3][0]*Grey_Dy)//17,Grey_Block[1]+(Grey_Block[2][1]*Grey_Dx+Grey_Block[3][1]*Grey_Dy)//17
 Grey_Fx,Grey_Fy,Grey_I=Grey_X&15,Grey_Y&15,(Grey_Y>>4)*Width+(Grey_X>>4)
 return((Pixels[Grey_I]*(16-Grey_Fx)+Pixels[Grey_I+1]*Grey_Fx)*(16-Grey_Fy)+Grey_Fy*(Pixels[Grey_I+Width]*(16-Grey_Fx)+Pixels[Grey_I+Width+1]*Grey_Fx))>>8
while Done<1:
 Name=0
 try:
  Name=input('file: ').strip()
  Pixels=open(Name,'rb').read()
  Width,Height=[int(Pgm_Field)for Pgm_Field in Pixels.split()[1:3]]
  Pixels=Pixels[-Height*Width:]+bytes([128])*Height*Width
  Posed=Pose()
  Found=len(Posed[1])
  Walk(*Posed)
  Product=1
  for Modulus in Residues:Product*=Modulus
  Value=sum(Residues[Crt_M]*Product//Crt_M*pow(Product//Crt_M,-1,Crt_M)for Crt_M in Residues)
  for Left_Out in[1,*Residues]:
   Rest=Product//Left_Out
   Done=Rest>>128>Value%Rest
   if Done:break
  print('%d@'%Found,len(Residues))
 except:
  if not Name:break
  print('cannot read')
if Done:
 Primer=open('b.py','rb').read()
 open('c.py','wb').write(Primer[:S2]+d(Value%Rest,Primer))
"""

# (role, letter of record, long name), grouped by the typed text's top-level
# statements in their order; a group's module-scope role first.  The letters
# are the typed text's: those of the 2026-10-22 rename-and-rewrite search and
# the convergence of ruling 60 (2026-10-23; changeset/RESULTS-2026-10-22.md,
# CONVERGENCE-2026-10-23.md) for the code that stayed, and those of the
# measured stage-2 revamp readers (build/stage2-revamp/headerless/ V8, cuts/
# C7, 2026-11-05) for ft's residue read and the main loop's reconstruction;
# since 2026-11-06 those of land D's fold (the three hand passes' changes
# re-marked here, their renames, line breaks and order, then the rename and
# rewrite searches under the chain's upper primer, held to 217 R2 blocks:
# build/stage2-revamp/landD/fold/RESULTS.md); since landD2 (2026-11-06,
# the block pin gone: a step kept when the upper typed total falls and the
# lower rises by at most one, gen.gate_payload passing) those of the fold's
# declined winners re-measured and the searches' rounds to convergence
# (build/stage2-revamp/landD2/RESULTS.md); since landD3/apply (2026-11-06,
# round 3's short form under the owner's lifted audit rules: the CRT by
# pow, the 72-column joins, any(), the line breaks re-placed, one rename and
# one rewrite search round; build/stage2-revamp/landD3/apply/RESULTS.md)
# those of that round; since card 5 of the stage-1 revamp's landing plan
# (2026-11-06 night, bootstrap/STAGE1-REVAMP-2026-11-06.md) those of b.py's
# rename and rewrite search under the chain build's new a.py
# (run_search_cv.py, orders (0,1,2,3,4,6)), landed by
# changeset/land_reader.py after its three rewrites (two flips and a
# commutation) were replayed on TEMPLATE by hand, and those of the second
# such search under the a.py rebuilt on that reader, landed the same way
# (two commutations replayed by hand, Combs_Span re-lettered, def Combs
# moved after def Walk with --allow-permute); since 2026-11-08 those of the
# search under the chain build's a.py of 2026-11-07 (run_search_cv.py with
# the binding swaps and the order families, orders (0,1,2,3,4,6); 9,306 to
# 9,195 exact bits), landed the same way after its 23 rewrites (10 sub, 7
# iter, 3 minmax, a comm, a flip and a splitnl that writes Bulls' pitch, x
# and y as three statements) were replayed on TEMPLATE, the 22 that move
# tokens by rewrites.gen in role names, matched against the letter text:
# t and i exchanged (Cells, Timing), c and k (Posed, Found), Rest p to m,
# Walk q to p, Axes sz to q, and in def Bulls b, z, s, c, p, r, ss for
# Bulls_Bits, Found, Col and X, End, R4, P, Y; Walk_Placed sz to ss; then
# those of the second such search of 2026-11-08 (under the a.py rebuilt on
# the joint stage's letters; 9,148 to 9,138 exact bits), landed the same
# way after its ten rewrites (4 sub, 2 iter, 2 comm, a flip and a minmax)
# were replayed on TEMPLATE: in def Bulls x and j exchanged (Span, Hits);
# then those of the two searches of 2026-12-01, the extreme run under the
# counting rule 2497 (9,095 to 9,090 exact bits, then 9,084 to 9,083), each
# landed by land_reader.py --replay inside the alternation: the first after
# six rewrites (a top-level def moved, four comm, a sub) with n and en
# exchanged, the second after one iter rewrite;
# the history of the earlier re-marks is in NOTES.md.  The history above
# names each landing's letters as they were; the group headers below name
# each group's top-level role, not its letter (since 2026-11-08, card 19 of
# bootstrap/PIPELINE-REVIEW-2026-11-08.md), so a re-lettering leaves them as
# they are and only the rows' letters change.
ROLE_TABLE = (
    # def Pose
    ('Pose', 'de', 'pose_frame'),
    ('Pose_Bulls', 's', 'bullseyes'),
    ('Pose_Thr', 'a', 'binarise_threshold'),
    ('Pose_G', 's', 'grey_level'),
    ('Pose_Best', 'm', 'pose_score'),
    ('Pose_Tie', 'm', 'pose_nearness'),
    ('Pose_Rot', 'k', 'frame_rotation'),
    ('Pose_Turns', 'j', 'frame_turns'),
    ('Pose_Ck', 'm', 'cand_hits'),
    ('Pose_Cx', 'x', 'cand_x'),
    ('Pose_Cy', 'y', 'cand_y'),
    ('Pose_Cp', 'p', 'cand_pitch'),
    ('Pose_Tr', 'r', 'try_rotation'),
    ('Pose_Tt', 'v', 'try_turns'),
    ('Pose_Hits', 'm', 'hits'),
    ('Pose_X', 'x', 'bull_x'),
    ('Pose_Y', 'y', 'bull_y'),
    ('Pose_P', 'p', 'bull_pitch'),
    ('Pose_Seed', 's', 'seed'),
    # def Fit
    ('Fit', 'en', 'fit_centre'),
    ('Fit_Block', 's', 'fit_block'),
    ('Fit_Pitch', 'r', 'fit_pitch'),
    ('Fit_Dx', 'k', 'offset_x'),
    ('Fit_Dy', 'j', 'offset_y'),
    ('Fit_Step', 'h', 'step'),
    ('Fit_Best', 'm', 'fit_score'),
    ('Fit_Tie', 'm', 'fit_nearness'),
    ('Fit_Tx', 'r', 'try_x'),
    ('Fit_Ty', 'v', 'try_y'),
    # Cells = ...
    ('Cells', 'v', 'data_modules'),
    ('Cells_Dx', 'x', 'data_dx'),
    ('Cells_Dy', 'y', 'data_dy'),
    # def Score
    ('Score', 'ss', 'timing_score'),
    ('Score_Seed', 's', 'scored_seed'),
    ('Score_Dx', 'x', 'score_dx'),
    ('Score_Dy', 'y', 'score_dy'),
    ('Score_K', 'm', 'score_parity'),
    # Rings = ...
    ('Rings', 'y', 'ring_modules'),
    ('Rings_Dx', 'x', 'ring_dx'),
    ('Rings_Dy', 'y', 'ring_dy'),
    ('Rings_I', 's', 'ring_step'),
    # Timing = ...
    ('Timing', 'h', 'timing_modules'),
    ('Timing_Dx', 'x', 'timing_dx'),
    ('Timing_Dy', 'y', 'timing_dy'),
    # def Read
    ('Read', 'n', 'read_data_block'),
    ('Sample_Dx', 'x', 'cell_dx'),
    ('Sample_Dy', 'y', 'cell_dy'),
    ('Sample_Tx', 'x', 'sorted_dx'),
    ('Sample_Ty', 'y', 'sorted_dy'),
    ('Sample_Tk', 'm', 'sorted_parity'),
    ('Read_Block', 's', 'data_block'),
    ('Read_Grey', 'z', 'data_grey'),
    ('Read_Thr', 'r', 'data_threshold'),
    ('Read_Sorted', 'x', 'timing_sorted'),
    ('Read_Dx', 'x', 'read_dx'),
    ('Read_Dy', 'y', 'read_dy'),
    ('Read_Bits', 's', 'plain_read'),
    ('Read_Flip', 'r', 'flip_index'),
    ('Read_Cand', 'r', 'candidate'),
    # def Axes
    ('Axes', 'q', 'seed_axes'),
    ('Axes_X', 'x', 'seed_x'),
    ('Axes_Y', 'y', 'seed_y'),
    ('Axes_P', 'p', 'seed_pitch'),
    ('Axes_R', 'r', 'rotation'),
    ('Axes_T', 'v', 'quarter_turns'),
    ('Axes_Cos', 's', 'cosine'),
    ('Axes_I', 'h', 'turn_index'),
    # def Bulls
    ('Bulls', 'e', 'find_bullseyes'),
    ('Bulls_Bits', 'b', 'frame_bits'),
    ('Bulls_Found', 'z', 'found'),
    ('Bulls_Row', 'h', 'pixel_row'),
    ('Bulls_C4', 'm', 'row_centre_x4'),
    ('Bulls_Span', 'j', 'row_span_x2'),
    ('Bulls_Col', 's', 'centre_column'),
    ('Bulls_Near', 's', 'known_bullseye'),
    ('Bulls_Top', 'q', 'window_top'),
    ('Bulls_End', 'a', 'window_end'),
    ('Bulls_Miss', 'k', 'column_miss'),
    ('Bulls_R4', 'p', 'column_centre_x4'),
    ('Bulls_CSpan', 'v', 'column_span_x2'),
    ('Bulls_Cr', 'r', 'cand_centre_x4'),
    ('Bulls_Ct', 'v', 'cand_span_x2'),
    ('Bulls_X', 's', 'centre_x'),
    ('Bulls_Y', 'ss', 'centre_y'),
    ('Bulls_P', 'r', 'pitch'),
    ('Bulls_Hits', 'x', 'ring_hits'),
    ('Bulls_Rx', 'x', 'check_dx'),
    ('Bulls_Ry', 'y', 'check_dy'),
    ('Bulls_Rk', 'm', 'check_ink'),
    # def Walk
    ('Walk', 'p', 'walk_blocks'),
    ('Walk_Pitch', 'r', 'walk_pitch'),
    ('Walk_Queue', 'v', 'queue'),
    ('Walk_Seen', 'z', 'seen_cells'),
    ('Walk_Placed', 'ss', 'placed'),
    ('Walk_Cell', 'bs', 'cell_size'),
    ('Walk_Block', 's', 'current'),
    ('Walk_Key', 'j', 'cell_key'),
    ('Walk_Seed', 'q', 'seed_number'),
    ('Walk_Row', 'a', 'block_row'),
    ('Walk_Col', 'h', 'block_column'),
    ('Walk_Axis', 'x', 'axis'),
    ('Walk_Along', 'y', 'along'),
    ('Walk_Sign', 'k', 'sign'),
    ('Walk_Nbr', 'm', 'neighbour'),
    ('Walk_Read', 'j', 'block_read'),
    ('Walk_Dir', 'x', 'direction'),
    ('Walk_Sgn', 'y', 'direction_sign'),
    # def Combs
    ('Combs', 'w', 'find_combs'),
    ('Combs_Line', 's', 'bit_line'),
    ('Combs_Edges', 'z', 'run_starts'),
    ('Combs_At', 'j', 'edge_at'),
    ('Combs_Run', 'x', 'ink_run'),
    ('Combs_First', 'm', 'first_centre_x2'),
    ('Combs_Span', 'j', 'span_x2'),
    ('Combs_K', 'y', 'inner_offset'),
    # def Grey
    ('Grey', 'bs', 'grey_at'),
    ('Grey_Block', 's', 'grey_block'),
    ('Grey_Dx', 'x', 'grey_dx'),
    ('Grey_Dy', 'y', 'grey_dy'),
    ('Grey_X', 's', 'at_x'),
    ('Grey_Y', 'r', 'at_y'),
    ('Grey_Fx', 'm', 'frac_x'),
    ('Grey_Fy', 'k', 'frac_y'),
    ('Grey_I', 'j', 'pixel_index'),
    # the session (module scope): the residue store, the frame globals, the main loop;
    # the reconstruction (the CRT by pow since landD3/apply, 2026-11-06), the leave-one-out
    # guard, the close
    ('Pgm_Field', 'y', 'pgm_field'),
    ('Done', 'j', 'done'),
    ('Residues', 'b', 'residues'),
    ('Name', 's', 'frame_name'),
    ('Width', 'g', 'frame_width'),
    ('Height', 'c', 'frame_height'),
    ('Pixels', 'z', 'frame_pixels'),
    ('Posed', 'm', 'posed'),
    ('Found', 'a', 'bullseyes_found'),
    ('Value', 'r', 'crt_value'),
    ('Product', 'c', 'modulus_product'),
    ('Modulus', 'x', 'modulus'),
    ('Crt_M', 'y', 'crt_modulus'),
    ('Left_Out', 'x', 'left_out'),
    ('Rest', 'k', 'product_rest'),
    # Primer, on the letter of the frame's Pixels (a split since 2026-11-07; until then on Posed's)
    ('Primer', 'z', 'primer'),
)
LETTERS = {r: c for r, c, _ in ROLE_TABLE}
LONG_NAMES = {r: n for r, _, n in ROLE_TABLE}
ROLES = tuple(LETTERS)
assert len(ROLES) == len(ROLE_TABLE), 'a role listed twice'


# ---- texts -------------------------------------------------------------------

def region(src):
    """The text between the line BEGIN and the line END (make_typed's region)."""
    return src.split(BEGIN + '\n', 1)[1].split(END, 1)[0]


def typed_region(path=READER):
    """reader_lite_v1.py's region, read as bytes (so a changed line end cannot
    pass unseen)."""
    return region(open(path, 'rb').read().decode('ascii'))


def drop_shared(text):
    """The text without its shared block (the marker lines included), as
    make_typed.drop_shared and count_reader.typed_text drop it."""
    out, inside = [], False
    for line in text.splitlines(keepends=True):
        bare = line.rstrip('\r\n')
        if bare == SHARED_BEGIN:
            assert not inside, 'nested shared block'
            inside = True
        elif bare == SHARED_END:
            assert inside, 'end of a shared block that never began'
            inside = False
        elif not inside:
            out.append(line)
    assert not inside, 'shared block never ends'
    return ''.join(out)


def shared_block(text):
    """The shared block's lines, the two markers included, verbatim."""
    lines = text.splitlines(keepends=True)
    a = [i for i, s in enumerate(lines) if s.rstrip('\r\n') == SHARED_BEGIN]
    b = [i for i, s in enumerate(lines) if s.rstrip('\r\n') == SHARED_END]
    assert len(a) == len(b) == 1 and a[0] < b[0], 'one shared block expected'
    return ''.join(lines[a[0]:b[0] + 1])


def rename(text, names):
    """Replace every NAME token that is a key of names by its value: word
    boundaries are the tokenizer's, strings and comments are not touched."""
    toks = [t for t in tokenize.generate_tokens(io.StringIO(text).readline)
            if t.type == tokenize.NAME and t.string in names]
    lines = text.split('\n')
    for t in reversed(toks):
        (row, c0), (_, c1) = t.start, t.end
        lines[row - 1] = lines[row - 1][:c0] + names[t.string] + lines[row - 1][c1:]
    return '\n'.join(lines)


def typed_text():
    """rename(TEMPLATE, LETTERS): the text that must be reader_lite_v1.py's region."""
    return rename(TEMPLATE, LETTERS)


# ---- the binding structure ---------------------------------------------------

COMPS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
REFUSED = (ast.Lambda, ast.ClassDef, ast.Global, ast.Nonlocal, ast.NamedExpr, ast.Import,
           ast.ImportFrom, ast.With, ast.AsyncFunctionDef, ast.AsyncFor, ast.AsyncWith,
           ast.Delete, ast.Match)


def bindings(src):
    """Python's binding structure of a program in the reader's subset: the
    module, functions (plain positional parameters, no defaults, no
    decorators) and comprehensions (each its own scope, its first iterable
    evaluated in the enclosing one); every other construct that binds or
    scopes a name is refused.  Scopes are labelled by position ('m', 'm.f3',
    'm.f3.c2', ...), so two programs that differ only in their names get the
    same labels.  -> (occurrences, bound, nodes): occurrences = [(name, ctx,
    scope, home)] in traversal order, ctx 'def', 'arg', 'Store' or 'Load',
    home the label of the scope the name resolves to (None: free, a builtin
    or undefined); bound = {label: names bound there}; nodes = {label: the
    scope's ast node}."""
    tree = ast.parse(src)
    bound, nodes, parent, count, occ = {'m': set()}, {'m': tree}, {'m': None}, {}, []

    def label(of, kind, node):
        count[of, kind] = count.get((of, kind), 0) + 1
        new = f'{of}.{kind}{count[of, kind]}'
        bound[new], nodes[new], parent[new] = set(), node, of
        return new

    def visit(node, at):
        if isinstance(node, REFUSED) or (isinstance(node, ast.ExceptHandler) and node.name):
            raise ValueError(f'outside the analysed subset: {type(node).__name__} '
                             f'at line {getattr(node, "lineno", "?")}')
        if isinstance(node, ast.FunctionDef):
            a = node.args
            if (a.defaults or a.kw_defaults or a.kwonlyargs or a.vararg or a.kwarg
                    or a.posonlyargs or node.decorator_list or node.returns):
                raise ValueError(f'function {node.name}: only plain positional parameters')
            bound[at].add(node.name)
            occ.append((node.name, 'def', at))
            f = label(at, 'f', node)
            for p in a.args:
                bound[f].add(p.arg)
                occ.append((p.arg, 'arg', f))
            for s in node.body:
                visit(s, f)
            return
        if isinstance(node, COMPS):
            visit(node.generators[0].iter, at)
            c = label(at, 'c', node)
            for i, g in enumerate(node.generators):
                if g.is_async:
                    raise ValueError('async comprehension')
                if i:
                    visit(g.iter, c)
                visit(g.target, c)
                for cond in g.ifs:
                    visit(cond, c)
            for part in ((node.key, node.value) if isinstance(node, ast.DictComp) else (node.elt,)):
                visit(part, c)
            return
        if isinstance(node, ast.Name):
            if isinstance(node.ctx, ast.Store):
                bound[at].add(node.id)
            occ.append((node.id, type(node.ctx).__name__, at))
            return
        for child in ast.iter_child_nodes(node):
            visit(child, at)

    for s in tree.body:
        visit(s, 'm')

    def resolve(name, at):
        while at is not None:
            if name in bound[at]:
                return at
            at = parent[at]
        return None

    return [(n, ctx, at, resolve(n, at)) for n, ctx, at in occ], bound, nodes


def check_bindings(template=TEMPLATE, letters=LETTERS, typed=None):
    """The roles are the typed program's bindings.  typed: the typed text
    (default: reader_lite_v1.py's region); both texts without the shared
    block.  -> a list of problems (empty: proved)."""
    typed = drop_shared(typed_region() if typed is None else typed)
    occ_t, _, _ = bindings(typed)
    occ_r, bound_r, _ = bindings(drop_shared(template))
    problems = []
    if len(occ_t) != len(occ_r):
        return [f'the two texts differ in structure ({len(occ_t)} and {len(occ_r)} names)']
    home = {}
    for at, names in bound_r.items():
        for n in names:
            if n in letters:
                home.setdefault(n, set()).add(at)
            else:
                problems.append(f'{n} is bound in scope {at} but is not a role')
    for r, ats in sorted(home.items()):
        if len(ats) != 1:
            problems.append(f'role {r} is bound in more than one scope: {sorted(ats)}')
    for (nt, ct, at_t, ht), (nr, cr, at_r, hr) in zip(occ_t, occ_r):
        where = f'{nr} ({ct} in scope {at_r})'
        if (ct, at_t) != (cr, at_r):
            problems.append(f'{where}: the texts differ in structure here')
        elif nr in letters:
            if letters[nr] != nt:
                problems.append(f'{where}: the typed text has {nt}, the letter of record is {letters[nr]}')
            elif hr != ht:
                problems.append(f'{where}: the role resolves to scope {hr}, the letter {nt} to {ht}')
        elif nr != nt:
            problems.append(f'{where}: the typed text has {nt}')
        elif ht is not None or (nt not in FREE and not hasattr(builtins, nt)):
            problems.append(f'{where}: a name the reader binds that is not a role')
    for r in sorted(set(letters) - set(home)):
        problems.append(f'role {r} is never bound in the template')
    return problems


def splits(template=TEMPLATE, letters=LETTERS):
    """The letters that serve two or more roles within one scope ->
    [(scope label, letter, roles)], in label order."""
    _, bound, _ = bindings(drop_shared(template))
    out = []
    for at in sorted(bound):
        by = {}
        for n in bound[at]:
            if n in letters:
                by.setdefault(letters[n], []).append(n)
        out += [(at, c, tuple(sorted(rs))) for c, rs in sorted(by.items()) if len(rs) > 1]
    return out


World = tuple            # _flow: per split letter its last role (or None), per flag its truth
Worlds = frozenset       # a set of World: the paths that reach a point


def _bool_like(v: ast.expr) -> str | None:
    """-> 'T' / 'F' for a constant 0, 1, False or True, 'U' for a comparison
    or a 'not', None for anything else (a value that is not known to be a
    truth value of 0 or 1)."""
    if isinstance(v, ast.Constant) and type(v.value) in (int, bool) and v.value in (0, 1):
        return 'T' if v.value else 'F'
    if isinstance(v, ast.Compare) or (isinstance(v, ast.UnaryOp) and isinstance(v.op, ast.Not)):
        return 'U'
    return None


def _flags(body: list[ast.stmt], roles: set[str]) -> list[str]:
    """The roles of one scope whose every store is an assignment of a truth
    value (_bool_like; a name target, or a tuple target from a tuple value of
    the same length): their truth is tracked, so that a test of one can
    prune the paths it excludes."""
    stores, bad = {}, set()

    def note(t: ast.expr, v: ast.expr | None) -> None:
        if isinstance(t, ast.Name):
            stores.setdefault(t.id, []).append(v)
        elif isinstance(t, (ast.Tuple, ast.List)):
            vs = v.elts if isinstance(v, (ast.Tuple, ast.List)) and len(v.elts) == len(t.elts) else None
            for k, e in enumerate(t.elts):
                note(e, vs[k] if vs is not None and not isinstance(e, ast.Starred) else None)
        elif isinstance(t, ast.Starred):
            note(t.value, None)

    def walk(stmts: list[ast.stmt]) -> None:
        for s in stmts:
            if isinstance(s, ast.FunctionDef):
                bad.add(s.name)
                continue
            if isinstance(s, ast.Assign):
                for t in s.targets:
                    note(t, s.value)
            elif isinstance(s, ast.AugAssign):
                note(s.target, None)
            elif isinstance(s, ast.For):
                note(s.target, None)
            for f in ('body', 'orelse', 'finalbody'):
                walk(getattr(s, f, []) or [])
            for h in getattr(s, 'handlers', []) or []:
                walk(h.body)

    walk(body)
    return sorted(r for r in roles if r in stores and r not in bad
                  and all(v is not None and _bool_like(v) is not None for v in stores[r]))


def _flow(body: list[ast.stmt], split: set[str], letters: dict[str, str], params: list[str], at: str,
          calls: dict[str, set[str]] | None = None) -> list[str]:
    """Reaching roles over one scope's statements, path by path: the state is
    a set of worlds, each world the role whose store was the last one of
    every split letter (None: no store yet) and the truth ('T', 'F', 'U') of
    every truth flag of the scope (_flags).  At every load of a split role,
    no world may hold another role of its letter.  A test of a flag (NAME,
    'not NAME', NAME<1, NAME>0) keeps on each branch the worlds it allows,
    so a path the program cannot take is not followed (a close reached only
    when a flag is true sees only the worlds where it was made true).  Loops
    run to a fixed point; an except handler may be entered from any
    statement boundary of its try body and any loop head inside it.
    calls (the module scope only): {module function role: the module-level
    split roles it reads, itself or through the functions it calls}; every
    call of one at module level is a load of those roles at that point.
    -> problems."""
    shared = sorted({letters[r] for r in split})
    flags = _flags(body, set(letters) - set(split))
    li = {c: k for k, c in enumerate(shared)}
    fi = {r: len(shared) + k for k, r in enumerate(flags)}
    flag_of = {}
    for r in flags:
        flag_of.setdefault(letters[r], []).append(r)
    start = [None] * len(shared) + ['F'] * len(flags)
    for p in params:
        if p in split:
            start[li[letters[p]]] = p
        if p in fi:
            start[fi[p]] = 'U'
    calls = calls or {}
    problems, loops = [], []
    EMPTY = frozenset()

    def say(msg: str) -> None:
        if msg not in problems:
            problems.append(msg)

    def see(role: str, ws: Worlds, line: int, what: str) -> None:
        k = li[letters[role]]
        other = sorted({w[k] for w in ws} - {role, None})
        if other:
            say(f'scope {at}, line {line}: {what} can see a store of {other}')

    def loads(node: ast.AST, ws: Worlds) -> None:
        if not ws:
            return
        for n in ast.walk(node):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                if n.id in split:
                    see(n.id, ws, n.lineno, f'a load of {n.id}')
                for r in sorted(calls.get(n.id, ())):
                    see(r, ws, n.lineno, f'a call of {n.id} (it reads {r})')

    def put(w: World, name: str, truth: str) -> World:
        w = list(w)
        if name in split:
            w[li[letters[name]]] = name
        for r in flag_of.get(letters.get(name), ()):
            w[fi[r]] = truth if r == name else 'U'
        return tuple(w)

    def store(t: ast.expr, ws: Worlds, v: ast.expr | None = None) -> Worlds:
        if not ws:
            return ws
        if isinstance(t, ast.Name):
            truth = (_bool_like(v) if v is not None else None) or 'U'
            return frozenset(put(w, t.id, truth) for w in ws)
        if isinstance(t, (ast.Tuple, ast.List)):
            vs = v.elts if isinstance(v, (ast.Tuple, ast.List)) and len(v.elts) == len(t.elts) else None
            for k, e in enumerate(t.elts):
                ws = store(e, ws, vs[k] if vs is not None else None)
            return ws
        if isinstance(t, ast.Starred):
            return store(t.value, ws)
        loads(t, ws)                        # a subscript or attribute target loads its parts
        return ws

    def refine(test: ast.expr | None, ws: Worlds, outcome: bool) -> Worlds:
        """The worlds in which test can come out as outcome."""
        if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
            return refine(test.operand, ws, not outcome)
        if (isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.left, ast.Name)
                and test.left.id in fi and isinstance(test.comparators[0], ast.Constant)):
            op, c = test.ops[0], test.comparators[0].value
            if (isinstance(op, ast.Lt) and c == 1) or (isinstance(op, ast.Gt) and c == 0):
                return refine(test.left, ws, outcome != isinstance(op, ast.Lt))
            return ws
        if isinstance(test, ast.BoolOp) and isinstance(test.op, ast.And) and outcome:
            for v in test.values:
                ws = refine(v, ws, True)
            return ws
        if isinstance(test, ast.BoolOp) and isinstance(test.op, ast.Or) and not outcome:
            for v in test.values:
                ws = refine(v, ws, False)
            return ws
        if isinstance(test, ast.Name) and test.id in fi:
            k, want = fi[test.id], 'T' if outcome else 'F'
            return frozenset(w[:k] + (want,) + w[k + 1:] for w in ws if w[k] in (want, 'U'))
        return ws

    def join(*states: Worlds) -> Worlds:
        return frozenset().union(*states)

    def run(stmts: list[ast.stmt], ws: Worlds, rec: list | None) -> Worlds:
        for s in stmts:
            if not ws:
                return EMPTY
            if rec is not None:
                rec.append(ws)
            ws = stmt(s, ws, rec)
        if rec is not None and ws:
            rec.append(ws)
        return ws

    def loop(target: ast.expr | None, test: ast.expr | None, body: list[ast.stmt], ws: Worlds,
             rec: list | None) -> Worlds:
        head = ws
        while True:
            if rec is not None:
                rec.append(head)
            loops.append(([], []))
            if test is not None:
                loads(test, head)
                entry = refine(test, head, True)
            else:
                entry = store(target, head)
            end = run(body, entry, rec)
            breaks, conts = loops.pop()
            new = join(head, end, *conts)
            if new == head:
                done = refine(test, head, False) if test is not None else head
                return join(done, *breaks)
            head = new

    def stmt(s: ast.stmt, ws: Worlds, rec: list | None) -> Worlds:
        if isinstance(s, ast.Assign):
            loads(s.value, ws)
            for t in s.targets:
                ws = store(t, ws, s.value)
            return ws
        if isinstance(s, ast.AugAssign):
            if isinstance(s.target, ast.Name):
                loads(ast.Name(id=s.target.id, ctx=ast.Load(), lineno=s.lineno), ws)
            loads(s.value, ws)
            return store(s.target, ws)
        if isinstance(s, (ast.Expr, ast.Assert)):
            loads(s, ws)
            return ws
        if isinstance(s, ast.Return):
            loads(s, ws)
            return EMPTY
        if isinstance(s, ast.If):
            loads(s.test, ws)
            return join(run(s.body, refine(s.test, ws, True), rec),
                        run(s.orelse, refine(s.test, ws, False), rec))
        if isinstance(s, ast.For):
            assert not s.orelse, 'for ... else'
            loads(s.iter, ws)
            return loop(s.target, None, s.body, ws, rec)
        if isinstance(s, ast.While):
            assert not s.orelse, 'while ... else'
            return loop(None, s.test, s.body, ws, rec)
        if isinstance(s, ast.Try):
            assert not s.orelse and not s.finalbody, 'try ... else / finally'
            seen = []
            end = run(s.body, ws, seen)
            entry = join(ws, *seen)
            if rec is not None:
                rec += seen
            return join(end, *(run(h.body, entry, rec) for h in s.handlers))
        if isinstance(s, ast.Break):
            loops[-1][0].append(ws)
            return EMPTY
        if isinstance(s, ast.Continue):
            loops[-1][1].append(ws)
            return EMPTY
        if isinstance(s, (ast.FunctionDef, ast.Pass)):
            return ws
        raise ValueError(f'statement outside the analysed subset: {type(s).__name__}')

    run(body, frozenset([tuple(start)]), None)
    return problems


def _module_calls(occ: list[tuple], nodes: dict[str, ast.AST], split_m: set[str],
                  tree: ast.Module) -> tuple[dict[str, set[str]], list[str]]:
    """The module's functions and what each reads of the module-level split
    roles split_m, itself or through the module functions it names.  Also
    the problems that would let a call escape the analysis: a module
    function used as a value (not called by name), a call of a computed
    function (neither a name nor a method), a generator expression at
    module level that is not a call's argument, a generator function (a
    yield or yield from anywhere in a def or lambda: its body, and so its
    reads of module globals, runs at each next(), after the call site the
    analysis charges), and a function that returns a generator expression
    (one in a return's value, or as a lambda's body, that is not a call's
    argument there: its reads run when it is consumed, after the call).
    -> ({role: roles}, problems)."""
    funcs = {nodes[at].name: at for at in nodes
             if at.count('.') == 1 and isinstance(nodes[at], ast.FunctionDef)}
    reads = {f: set() for f in funcs}
    names = {f: set() for f in funcs}
    for n, ctx, where, home in occ:
        if home != 'm' or ctx != 'Load':
            continue
        for f, lab in funcs.items():
            if where == lab or where.startswith(lab + '.'):
                if n in split_m:
                    reads[f].add(n)
                if n in funcs:
                    names[f].add(n)
    changed = True
    while changed:
        changed = False
        for f in funcs:
            for g in list(names[f]):
                if not reads[g] <= reads[f]:
                    reads[f] |= reads[g]
                    changed = True
                if not names[g] <= names[f]:
                    names[f] |= names[g]
                    changed = True
    def where(n: ast.AST) -> tuple:
        return type(n).__name__, n.lineno, n.col_offset, n.end_lineno, n.end_col_offset

    problems, callee = [], set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            if isinstance(n.func, ast.Name):
                callee.add(where(n.func))
            elif not isinstance(n.func, ast.Attribute):
                problems.append(f'line {n.lineno}: a call of a computed function')
            for a in n.args:
                if isinstance(a, ast.GeneratorExp):
                    callee.add(where(a))
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and n.id in funcs and isinstance(n.ctx, ast.Load) and where(n) not in callee:
            problems.append(f'line {n.lineno}: the function {n.id} used as a value')
    for at, node in nodes.items():
        if at.count('.') == 1 and isinstance(node, ast.GeneratorExp) and where(node) not in callee:
            problems.append(f'line {node.lineno}: a module-level generator that is not a call argument')
    for n in ast.walk(tree):
        if isinstance(n, (ast.Yield, ast.YieldFrom)):
            problems.append(f'line {n.lineno}: a generator function ({type(n).__name__.lower()}: '
                            f'its reads run after the call)')
        ends = [n.value] if isinstance(n, ast.Return) and n.value else [n.body] if isinstance(n, ast.Lambda) else []
        for e in ends:
            for g in ast.walk(e):
                if isinstance(g, ast.GeneratorExp) and where(g) not in callee:
                    problems.append(f'line {g.lineno}: a function returning a generator expression '
                                    f'(its reads run after the call)')
    return {f: r for f, r in reads.items() if r}, problems


def check_splits(template: str = TEMPLATE, letters: dict[str, str] = LETTERS) -> list[str]:
    """Every split letter (splits()) can be two variables: no load of one of
    its roles can see a store of another (_flow, path by path).  A
    module-level split role may be read inside a function only where every
    module-level call that reaches the read (directly or through other
    functions) sees that role's store alone: the call is checked as a load
    at its statement (_module_calls; a function used as a value, a call of a
    computed function, a module-level generator outliving its statement, a
    generator function or a function returning a generator expression
    would escape that and is refused).  -> a list of problems (empty: proved)."""
    src = drop_shared(template)
    occ, _, nodes = bindings(src)
    problems, by_scope = [], {}
    for at, c, rs in splits(template, letters):
        by_scope.setdefault(at, set()).update(rs)
    calls = {}
    if 'm' in by_scope:
        calls, bad = _module_calls(occ, nodes, by_scope['m'], ast.parse(src))
        problems += bad
    for at, split in sorted(by_scope.items()):
        node = nodes[at]
        if isinstance(node, COMPS):
            problems.append(f'scope {at} is a comprehension and binds one letter in two roles')
            continue
        params = [p.arg for p in node.args.args] if isinstance(node, ast.FunctionDef) else []
        problems += _flow(node.body, split, letters, params, at, calls if at == 'm' else None)
    return problems


def check_long_names(names=LONG_NAMES, template=TEMPLATE, letters=LETTERS):
    """The long names: one per role, all distinct, snake_case, none a
    keyword, a builtin, d, S2, a method name of the text, a name of the
    shared block, a letter of record or a role.  -> problems."""
    problems = []
    if set(names) != set(letters):
        problems.append('LONG_NAMES and LETTERS name different roles')
    values = list(names.values())
    twice = sorted({v for v in values if values.count(v) > 1})
    if twice:
        problems.append(f'long names used twice: {twice}')
    attrs = {n.attr for n in ast.walk(ast.parse(template)) if isinstance(n, ast.Attribute)}
    shared = ast.parse(shared_block(template))
    shared_names = {n.id for n in ast.walk(shared) if isinstance(n, ast.Name)}
    shared_names |= {n.arg for n in ast.walk(shared) if isinstance(n, ast.arg)} | {'d'}
    for r, v in sorted(names.items()):
        why = ('not snake_case' if not re.fullmatch(r'[a-z][a-z0-9]*(_[a-z0-9]+)*', v) else
               'a keyword' if keyword.iskeyword(v) or keyword.issoftkeyword(v) else
               'a builtin' if hasattr(builtins, v) else
               'a free name of the text' if v in FREE else
               'a method name of the text' if v in attrs else
               'a name of the shared block' if v in shared_names else
               'a letter of record' if v in letters.values() else
               'a role' if v in letters else None)
        if why:
            problems.append(f'long name {v!r} of {r} is {why}')
    return problems
