/* library hold: one book goes from a shelf to the reader's branch. Beats are 0-based here (B[0] = beat 1); data-b in the SVG is 1-based. */
FR={
  phone: {w:[190,440,520,480],  t:[190,430,260,450]},
  shelf: {w:[900,440,520,480],  t:[900,430,330,460]},
  road:  {w:[1260,440,1000,480], t:[1510,520,520,420]},
  desk:  {w:[2265,440,520,480], t:[2300,430,320,460]}
};
ORDER=["phone","shelf","road","desk"];

/* beat 1: Priya places the hold */
tl.fromTo("#btn",{scale:1,transformOrigin:"50% 50%"},{scale:.86,duration:.2,yoyo:true,repeat:1,ease:"sine.inOut"},T(0,1.6));
R("#placed",0,3.0,{scale:.8});

/* beat 2: the catalogue finds the copy */
camTo(1,1,0);
tl.to("#book",{opacity:1,duration:.3},T(1,1.9));
tl.fromTo("#ring",{opacity:0},{opacity:1,duration:.6},T(1,2.1));
R("#pick",1,3.0);

/* beat 3: the book leaves the shelf, lands on the van's roof and the van sets off */
camTo(2,2,0);
tl.to("#ring",{opacity:0,duration:.4},T(2,.2));
tl.to("#book",{x:561,y:42,duration:1.8,ease:"sine.inOut"},T(2,1.6));
tl.to(["#van","#book"],{x:"+=120",duration:3.4,ease:"sine.inOut"},T(2,3.8));

/* beat 4: the van reaches Elm branch, the book goes to the counter, the message arrives */
camTo(3,3,0);
tl.to("#van",{x:480,duration:2.0,ease:"sine.inOut"},T(3,.2));
tl.to("#book",{x:1041,duration:2.0,ease:"sine.inOut"},T(3,.2));
tl.to("#book",{x:1406,duration:1.0,ease:"sine.inOut"},T(3,2.4));
R("#ready",3,3.6,{y:12});
