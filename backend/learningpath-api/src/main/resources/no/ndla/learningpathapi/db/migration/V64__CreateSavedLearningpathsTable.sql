CREATE TABLE IF NOT EXISTS saved_learningpaths (
    learningpath_id bigint NOT NULL,
    feide_id text NOT NULL,
    created timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT saved_learningpaths_pkey PRIMARY KEY (learningpath_id, feide_id),
    CONSTRAINT saved_learningpaths_learningpath_id_fkey FOREIGN KEY (learningpath_id) REFERENCES learningpaths(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS saved_learningpaths_feide_id_created_idx ON saved_learningpaths USING btree (feide_id, created DESC);
