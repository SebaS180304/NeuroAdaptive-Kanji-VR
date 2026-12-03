-- =====================================================================
-- NeuroAdaptive VR -- final evaluation (D-F6-377 (1)) -- migration 0025 (up)
-- =====================================================================
-- Same item format as the kanji pre-test (0004), asked once after the last
-- visit: the participant's 15 effective kanji plus 5 never shown.
--   * final_evaluations     one row per participant: how it was taken
--   * final_eval_responses  one row per participant x kanji asked
-- kanji_id has no reference to kanji_items: the never-shown kanji are not
-- part of the content contract (app/pretest/final_unseen.json).
-- =====================================================================

CREATE TABLE final_evaluations (
    participant_id  UUID        PRIMARY KEY REFERENCES participants(id) ON DELETE CASCADE,
    modality        VARCHAR(16) NOT NULL CHECK (modality IN ('IN_PERSON', 'REMOTE')),
    -- Verbal consent to this extra measure, noted by the researcher; no row without it.
    verbal_consent  BOOLEAN     NOT NULL CHECK (verbal_consent),
    started_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    completed_at    TIMESTAMPTZ
);

CREATE TABLE final_eval_responses (
    participant_id        UUID        NOT NULL REFERENCES final_evaluations(participant_id) ON DELETE CASCADE,
    kanji_id              VARCHAR(32) NOT NULL,
    kanji_char            VARCHAR(4)  NOT NULL,
    studied               BOOLEAN     NOT NULL,             -- false = one of the 5 never shown
    seq                   SMALLINT    NOT NULL,
    self_report           VARCHAR(8)  NOT NULL CHECK (self_report IN ('NO', 'UNSURE', 'YES')),
    typed_reading         VARCHAR(64),
    typed_meaning         VARCHAR(64),
    reading_correct_auto  BOOLEAN,
    meaning_correct_auto  BOOLEAN,
    reading_correct       BOOLEAN,
    meaning_correct       BOOLEAN,
    classification        VARCHAR(16) NOT NULL
                          CHECK (classification IN ('UNKNOWN', 'PARTIALLY_KNOWN', 'KNOWN')),
    answered_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (participant_id, kanji_id),
    UNIQUE (participant_id, seq),
    CONSTRAINT ck_final_eval_prompts CHECK (
        (self_report = 'NO') = (reading_correct IS NULL AND meaning_correct IS NULL))
);
