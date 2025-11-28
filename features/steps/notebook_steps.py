from behave import given, when, then
from rhizome.notebook.bridge import NotebookCell, NotebookSession, session_to_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.event_log import EventLogEntry

@given('a notebook session "{session_id}" with the following cells:')
def step_impl(context, session_id):
    cells = []
    for row in context.table:
        cells.append(NotebookCell(
            id=row['id'],
            cell_type=row['type'],
            source=row['source']
        ))
    context.session = NotebookSession(id=session_id, cells=cells)

@when('the notebook session is bridged to events')
def step_impl(context):
    # Generate events from the session
    raw_events = session_to_events(context.session)
    
    # Convert to EventLogEntry objects for the reducer
    events = [EventLogEntry.from_dict(e) for e in raw_events]
    
    # Reduce into a graph
    context.graph = BackboneGraph()
    reduce_events(context.graph, events)

@then('the graph should contain a node "{node_id}"')
def step_impl(context, node_id):
    assert node_id in context.graph.nodes

@then('"{source_id}" should be linked to "{target_id}" with role "{role}"')
def step_impl(context, source_id, target_id, role):
    found = False
    for edge in context.graph.edges.values():
        if (edge.from_id == source_id and 
            edge.to_id == target_id and 
            edge.role == role):
            found = True
            break
    assert found, f"No edge found from {source_id} to {target_id} with role {role}"


@then('the node "{node_id}" should have a meta tag "{tag}"')
def step_node_has_meta_tag(context, node_id, tag):
    node = context.graph.nodes.get(node_id)
    assert node is not None, f"node {node_id} missing"
    assert tag in node.meta.tags, f"tag {tag} missing from {node.meta.tags}"


@then('the node "{node_id}" should have meta order {order:d}')
def step_node_has_meta_order(context, node_id, order):
    node = context.graph.nodes.get(node_id)
    assert node is not None, f"node {node_id} missing"
    meta_order = getattr(node.meta, "order", None)
    if isinstance(meta_order, dict):
        position = meta_order.get("position")
        assert position == order, f"expected order position {order}, got {position}"
    else:
        assert meta_order == order, f"expected order {order}, got {meta_order}"
