#lang racket
(require json)
;; DSL #1 — NightOwl: validated game discovery preferences.
(struct game-preferences (genre max-price min-rating) #:transparent)

(define (nightowl genre max-price min-rating)
  (unless (string? genre) (raise-argument-error 'nightowl "string?" genre))
  (unless (and (real? max-price) (>= max-price 0))
    (raise-argument-error 'nightowl "non-negative real?" max-price))
  (unless (and (real? min-rating) (<= 0 min-rating 5))
    (raise-argument-error 'nightowl "rating from 0 to 5" min-rating))
  (game-preferences genre max-price min-rating))

(define (preference-matches? prefs game)
  (and (or (string=? (game-preferences-genre prefs) "")
           (string-ci=? (game-preferences-genre prefs) (hash-ref game 'genre)))
       (<= (hash-ref game 'price) (game-preferences-max-price prefs))
       (>= (hash-ref game 'rating) (game-preferences-min-rating prefs))))

(define (process-request input)
  (define prefs
    (nightowl (hash-ref input 'genre)
              (hash-ref input 'max_price)
              (hash-ref input 'min_rating)))
  (define games (hash-ref input 'games))
  (hash 'ok #t
        'matching_ids
        (for/list ([game (in-list games)] #:when (preference-matches? prefs game))
          (hash-ref game 'id))))

(module+ main
  (define args (vector->list (current-command-line-arguments)))
  (if (equal? args '("serve"))
      (with-handlers ([exn:fail? (lambda (exn)
                                   (write-json (hash 'ok #f 'errors (list (exn-message exn))))
                                   (newline))])
        (write-json (process-request (read-json)))
        (newline))
      (let ([prefs (nightowl "RPG" 35 4.0)])
        (displayln "NightOwl DSL preference:")
        (displayln prefs)
        (displayln "The Flask app can call this DSL to filter its catalog."))))

(module+ test
  (require rackunit)
  (check-true (preference-matches?
               (nightowl "RPG" 35 4.0)
               (hash 'genre "RPG" 'price 29.99 'rating 4.7)))
  (check-false (preference-matches?
                (nightowl "RPG" 20 4.0)
                (hash 'genre "RPG" 'price 29.99 'rating 4.7)))
  (check-true (preference-matches?
               (nightowl "" 35 4.0)
               (hash 'genre "RPG" 'price 29.99 'rating 4.7))))
