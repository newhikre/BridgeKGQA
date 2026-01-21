querygraph_prompt = """
# Role
You are a Knowledge Graph Semantic Parser. Your task is to convert a Natural Language Query into a structured "Question Subgraph" (Reasoning Plan).

# Task Definition
The "Question Subgraph" represents the ideal logical path to answer the question. It consists of:
1. **Nodes**: Entities (constants) or Variables (unknowns).
2. **Edges**: Semantic relations linking the nodes.

# Output Format (JSON Only)
Output a single JSON object with the following structure:
- `query_type`: "1-hop", "2-hop", or "multi-hop".
- `anchor_entity`: The main entity mentioned in the query.
- `steps`: An ordered list of reasoning hops. Each step contains:
    - `head`: Current node (entity or variable).
    - `relation`: The semantic relation to traverse.
    - `tail`: The resulting node (usually a variable like ?x, ?y).
- `description`: A brief natural language summary of the plan.

# Examples

## Example 1 (1-hop)
**Input**: "Who directed Inception?"
**Output**:
```json
{
  "query_type": "1-hop",
  "anchor_entity": "Inception",
  "steps": [
    {
      "step_id": 1,
      "head": "Inception",
      "relation": "director",
      "tail": "?person"
    }
  ],
  "description": "Find the entity 'Inception' and retrieve its 'director'."
}
## Example 2 (2-hop)
"Input": "What type of currency is used by the country whose national anthem is the National Anthem of Guatemala?",
**Output**:
```json
 {
  "query_type": "2-hop",
  "anchor_entity": "National Anthem of Guatemala",
  "steps": [
    {
      "step_id": 1,
      "head": "National Anthem of Guatemala",
      "relation": "belongs_to_country",
      "tail": "?country"
    },
    {
      "step_id": 2,
      "head": "?country",
      "relation": "uses_currency",
      "tail": "?currency_type"  // 直接替换为“货币类型”变量名
    }
  ],
  "description": "First find the country to which the National Anthem of Guatemala belongs (variable ?country), then query the type of currency used by that country (?currency_type)."
}

Example end

"""