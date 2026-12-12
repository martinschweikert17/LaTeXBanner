;;; latexbanner.el --- ASCII banners for structuring LaTeX source files  -*- lexical-binding: t; -*-

;; Version: 0.2.1
;; Package-Requires: ((emacs "25.1"))
;; Keywords: tex

;;; Commentary:

;; `latex-banner' asks for a text, determines the sectioning level of
;; the current line, calls ~/bin/latexbanner and inserts the banner
;; directly above the current line.
;;
;; Level: if the current line holds a sectioning command (\part,
;; \chapter, \section, \subsection, ... \subparagraph, also with * or
;; [short title]), its level is used; otherwise "top".
;;
;; Installation: tools/install.py copies this file to ~/emacs;
;; ~/.emacs loads it when the LaTeX mode is turned on:
;;
;;   (add-hook 'latex-mode-hook
;;             (lambda () (load (expand-file-name "~/emacs/latexbanner.el") nil t)))

;;; Code:

(require 'subr-x)

(defgroup latex-banner nil
  "ASCII banners for structuring LaTeX source files."
  :group 'tex
  :prefix "latex-banner-")

(defcustom latex-banner-program "~/bin/latexbanner"
  "Path of the latexbanner program (the binary built by tools/install.py)."
  :type 'string)

(defcustom latex-banner-extra-args nil
  "Extra arguments for latexbanner, e.g. (\"--comment\" \"## \")."
  :type '(repeat string))

(defconst latex-banner--levels
  '("part" "chapter" "section" "subsection" "subsubsection"
    "paragraph" "subparagraph")
  "LaTeX sectioning commands; the names match the levels of latexbanner.")

(defconst latex-banner--heading-re
  (concat "^[ \t]*\\\\\\(" (regexp-opt latex-banner--levels) "\\)\\*?"
          "[ \t]*\\(?:\\[[^]\n]*\\]\\)?[ \t]*{\\([^}\n]*\\)")
  "Sectioning command at the start of a line.
Group 1: command, group 2: title (as far as it is on the same line).")

(defvar latex-banner-history nil
  "History of entered banner texts.")

(defun latex-banner--heading-at-line ()
  "Return (LEVEL . TITLE) if the line at point is a heading."
  (save-excursion
    (beginning-of-line)
    (when (looking-at latex-banner--heading-re)
      (cons (match-string-no-properties 1) (match-string-no-properties 2)))))

(defun latex-banner-current-heading ()
  "Return (LEVEL . TITLE) for the current line; LEVEL is \"top\" if none."
  (or (latex-banner--heading-at-line)
      (cons "top" nil)))

(defun latex-banner--run (text level)
  "Call latexbanner for TEXT at level LEVEL and return its output."
  (let ((errfile (make-temp-file "latexbanner-err")))
    (unwind-protect
        (with-temp-buffer
          (let* ((status
                  (apply #'call-process
                         (expand-file-name latex-banner-program) nil
                         (list t errfile) nil
                         (append (list "-l" level) latex-banner-extra-args
                                 (list "--" text))))
                 (err (with-temp-buffer
                        (insert-file-contents errfile)
                        (string-trim (buffer-string)))))
            (unless (eql status 0)
              (error "latexbanner failed (%s): %s" status err))
            (unless (string-empty-p err)
              (message "%s" err))
            (buffer-string)))
      (delete-file errfile))))

;;;###autoload
(defun latex-banner (text &optional level)
  "Insert a banner with TEXT directly above the current line.
The level is that of the sectioning command in the current line,
otherwise \"top\"; with a prefix argument it is asked for. \\n in
TEXT produces a line break."
  (interactive
   (let* ((heading (latex-banner-current-heading))
          (level (if current-prefix-arg
                     (completing-read
                      "Level: " (cons "top" latex-banner--levels) nil t
                      nil nil (car heading))
                   (car heading)))
          (default (cdr heading))
          (text (read-string
                 (if (and default (not (string-empty-p default)))
                     (format "Banner (%s) [%s]: " level default)
                   (format "Banner (%s): " level))
                 nil 'latex-banner-history default)))
     (list text level)))
  (when (string-empty-p text)
    (user-error "No text given"))
  (let* ((level (or level (car (latex-banner-current-heading))))
         (banner (latex-banner--run text level)))
    (beginning-of-line)
    (insert (string-trim-right banner "\n+") "\n")))

(provide 'latexbanner)
;;; latexbanner.el ends here
