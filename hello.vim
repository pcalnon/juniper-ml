" echo "Hello World, VimScript!"

" Delete initial conflict markers
" :4d
" :3d
" :1d

" Delete conflict markers from the current file, selecting the current change
:g/<<<<<<< HEAD/d
:g/=======/.,/^>>>>>/d

" echo "Done with Hello World, VimScript!"

:wq
