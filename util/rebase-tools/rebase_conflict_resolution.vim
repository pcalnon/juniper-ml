" echo "Hello World, VimScript!"

" Delete conflict markers from the current file, selecting the current change
:g/<<<<<<< HEAD/d
:g/=======/.,/^>>>>>/d

:wq
