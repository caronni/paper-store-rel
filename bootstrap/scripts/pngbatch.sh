for i in *.png; do echo $i; pngtopam $i | ppmtopgm >$i:r.pgm; done
