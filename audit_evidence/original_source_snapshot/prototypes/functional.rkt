#lang racket
;; Prototype 3 — Functional recommendations. Input data is not mutated.
(define games
  (list
   (hash 'title "Moonlit Vale" 'genre "RPG" 'price 29.99 'rating 4.7)
   (hash 'title "Star Circuit" 'genre "Racing" 'price 19.99 'rating 4.2)
   (hash 'title "Dreambound" 'genre "Adventure" 'price 24.99 'rating 4.5)
   (hash 'title "Ashen Kingdom" 'genre "RPG" 'price 39.99 'rating 4.8)
   (hash 'title "Pixel Harbor" 'genre "Simulation" 'price 14.99 'rating 4.0)))

(define (matches-preferences? game genre max-price)
  (and (string-ci=? (hash-ref game 'genre) genre)
       (<= (hash-ref game 'price) max-price)))

(define (recommend-games game-list genre max-price)
  (sort (filter (lambda (g) (matches-preferences? g genre max-price)) game-list)
        > #:key (lambda (g) (hash-ref g 'rating))))

(module+ main
  (displayln "Functional prototype — RPG games up to $35")
  (for-each (lambda (g)
              (printf "~a: $~a, rating ~a\n"
                      (hash-ref g 'title) (hash-ref g 'price) (hash-ref g 'rating)))
            (recommend-games games "RPG" 35)))

(module+ test
  (require rackunit)
  (check-equal? (map (lambda (g) (hash-ref g 'title))
                     (recommend-games games "RPG" 35))
                (list "Moonlit Vale"))
  (check-equal? (recommend-games games "Racing" 10) '()))
