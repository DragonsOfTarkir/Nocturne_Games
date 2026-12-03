#lang racket
(require json)
;; DSL #2 — SessionGuard: rules for validating gaming-session records.
(struct session-rule (max-minutes require-title?) #:transparent)

(define (session-guard max-minutes require-title?)
  (unless (exact-positive-integer? max-minutes)
    (raise-argument-error 'session-guard "positive integer?" max-minutes))
  (unless (boolean? require-title?)
    (raise-argument-error 'session-guard "boolean?" require-title?))
  (session-rule max-minutes require-title?))

(define (blank-title? title)
  (or (not (string? title)) (string=? (string-trim title) "")))

(define (validate-session rule title minutes)
  (append
   (if (and (session-rule-require-title? rule) (blank-title? title))
       (list "A game title is required.") '())
   (if (not (and (real? minutes) (> minutes 0)))
       (list "Duration must be greater than zero.")
       (if (> minutes (session-rule-max-minutes rule))
           (list (format "Duration exceeds the configured limit of ~a minutes."
                         (session-rule-max-minutes rule))) '()))))

(define (process-request input)
  (define rules (session-guard (hash-ref input 'max_minutes (lambda () 1440)) #t))
  (hash 'errors (validate-session rules
                                   (hash-ref input 'title (lambda () ""))
                                   (hash-ref input 'minutes (lambda () 0)))))

(module+ main
  (define args (vector->list (current-command-line-arguments)))
  (if (equal? args '("serve"))
      (with-handlers ([exn:fail? (lambda (exn)
                                   (write-json (hash 'errors (list (exn-message exn))))
                                   (newline))])
        (write-json (process-request (read-json)))
        (newline))
      (let ([rules (session-guard 1440 #t)])
        (displayln (validate-session rules "Moonlit Vale" 90))
        (displayln (validate-session rules "" 1500)))))

(module+ test
  (require rackunit)
  (check-equal? (validate-session (session-guard 360 #t) "Moonlit Vale" 90) '())
  (check-equal? (length (validate-session (session-guard 360 #t) "" 500)) 2))
