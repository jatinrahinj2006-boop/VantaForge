-- Graph Memory Engine schema for PostgreSQL.
-- Phase 2: enable pgvector and uncomment the embedding column/index.

CREATE EXTENSION IF NOT EXISTS pgcrypto;
-- CREATE EXTENSION IF NOT EXISTS vector;

-- Trigger function to automatically set updated_at on UPDATE
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TABLE IF NOT EXISTS graph_nodes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id TEXT NOT NULL,
  project_id TEXT,
  type TEXT NOT NULL CHECK (
    type IN (
      'concept',
      'bug',
      'pattern',
      'decision',
      'project',
      'milestone',
      'preference',
      'architecture'
    )
  ),
  content TEXT NOT NULL,
  normalized_content TEXT NOT NULL,
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  confidence DOUBLE PRECISION NOT NULL DEFAULT 0.75,
  source TEXT NOT NULL DEFAULT 'extractor' CHECK (source IN ('extractor', 'manual', 'handoff')),
  version INTEGER NOT NULL DEFAULT 1,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  deleted_at TIMESTAMPTZ DEFAULT NULL,
  expires_at TIMESTAMPTZ DEFAULT NULL
  -- embedding VECTOR(1536)
);

-- Apply trigger to graph_nodes
DROP TRIGGER IF EXISTS set_updated_at_nodes_trigger ON graph_nodes;
CREATE TRIGGER set_updated_at_nodes_trigger
  BEFORE UPDATE ON graph_nodes
  FOR EACH ROW
  EXECUTE FUNCTION set_updated_at();

CREATE UNIQUE INDEX IF NOT EXISTS graph_nodes_unique_memory
  ON graph_nodes (user_id, COALESCE(project_id, ''), type, normalized_content);

CREATE INDEX IF NOT EXISTS graph_nodes_lookup
  ON graph_nodes (user_id, project_id, type, updated_at DESC)
  WHERE deleted_at IS NULL;

CREATE INDEX IF NOT EXISTS graph_nodes_content_trgm_hint
  ON graph_nodes USING GIN (to_tsvector('english', content));

CREATE INDEX IF NOT EXISTS graph_nodes_active
  ON graph_nodes (user_id, project_id, updated_at DESC)
  WHERE deleted_at IS NULL AND (expires_at IS NULL OR expires_at > now());

CREATE TABLE IF NOT EXISTS graph_edges (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id TEXT NOT NULL,
  project_id TEXT,
  from_node UUID NOT NULL REFERENCES graph_nodes(id) ON DELETE CASCADE,
  to_node UUID NOT NULL REFERENCES graph_nodes(id) ON DELETE CASCADE,
  relationship TEXT NOT NULL CHECK (
    relationship IN (
      'learned_while_fixing',
      'used_in_project',
      'bug_appeared_in_project',
      'decision_for_project',
      'pattern_prevented_bug',
      'milestone_in_project',
      'depends_on',
      'similar_to',
      'supersedes'
    )
  ),
  weight DOUBLE PRECISION NOT NULL DEFAULT 0.5,
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (from_node, to_node, relationship)
);

-- Apply trigger to graph_edges
DROP TRIGGER IF EXISTS set_updated_at_edges_trigger ON graph_edges;
CREATE TRIGGER set_updated_at_edges_trigger
  BEFORE UPDATE ON graph_edges
  FOR EACH ROW
  EXECUTE FUNCTION set_updated_at();

CREATE INDEX IF NOT EXISTS graph_edges_from_lookup
  ON graph_edges (from_node, relationship);

CREATE INDEX IF NOT EXISTS graph_edges_to_lookup
  ON graph_edges (to_node, relationship);

CREATE INDEX IF NOT EXISTS graph_edges_updated_at_idx
  ON graph_edges (updated_at DESC);

-- Example RLS policies (uncomment to enable):
-- -- Enable RLS before deploying to multi-tenant production.
-- ALTER TABLE graph_nodes ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE graph_edges ENABLE ROW LEVEL SECURITY;
--
-- CREATE POLICY nodes_user_isolation ON graph_nodes
--   FOR ALL USING (user_id = current_user);
--
-- CREATE POLICY edges_user_isolation ON graph_edges
--   FOR ALL USING (user_id = current_user);

-- Phase 2 vector index example:
-- CREATE INDEX IF NOT EXISTS graph_nodes_embedding_hnsw
--   ON graph_nodes USING hnsw (embedding vector_cosine_ops);
