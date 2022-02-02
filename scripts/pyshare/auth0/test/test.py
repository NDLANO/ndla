from pprint import pprint

a = {}

inputs = [{
        'name': 'action1',
        'id': '123',
        'supported_triggers': [{
            'id': 'post-login',
            'version': 'v2'
        }]
    },{
        'name': 'action2',
        'id': '124',
        'supported_triggers': [{
            'id': 'post-login',
            'version': 'v2'
        }]
    },{
        'name': 'action3',
        'id': '125',
        'supported_triggers': [{
            'id': 'pre-login',
            'version': 'v2'
        }]
    }
]

outputs = {
    'post-login': [{
        'name': 'action1',
        'id': '123',
    }, {
        'name': 'action2',
        'id': '124',
    }],
    'pre-login': {
        'name': 'action3',
        'id': '125',
    }
}

# for action_spec in inputs:
#     action = {'ref': {'type': "action_id", 'value': action_spec['id']}, 'display_name': action_spec['name']}
#     for trigger in action_spec['supported_triggers']:
#         prev_actions = a.get(trigger['id'])
#         if prev_actions:
#             prev_actions.append(action)
#             a.update({trigger['id']: prev_actions})
#         else:
#             a.update({trigger['id']: [action]})

pprint(a)
