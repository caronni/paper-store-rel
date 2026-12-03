for i in *.jpg; do echo $i; djpeg -grey -pnm $i >$i:r.pgm; done
