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
