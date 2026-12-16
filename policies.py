"""Noiseless batch-diagnosis policies. No policy receives hidden truth."""
ARMS=('individual','family_screen','global_bsa','global_tree','community_r1','community_all')

def union(atoms):return tuple(sorted({i for atom in atoms for i in atom}))

def bsa(atoms,known_positive=False):
    """Sequential binary splitting with negative-left inference for right half."""
    if not atoms:return []
    if not known_positive:
        positive=(yield [union(atoms)])[0]
        if not positive:return [False]*len(atoms)
    if len(atoms)==1:return [True]
    middle=len(atoms)//2;left,right=atoms[:middle],atoms[middle:]
    left_positive=(yield [union(left)])[0]
    if left_positive:
        left_state=yield from bsa(left,True)
    else:
        left_state=[False]*len(left)
    right_state=yield from bsa(right,not left_positive)
    return left_state+right_state

def individual(families,reps):
    members=union(families);outcomes=yield [(i,) for i in members]
    return dict(zip(members,outcomes))

def family_screen(families,reps):
    screens=yield [tuple(f) for f in families]
    negative={i:False for f,result in zip(families,screens) if not result for i in f}
    members=tuple(i for f,result in zip(families,screens) if result for i in f)
    outcomes=yield [(i,) for i in members]
    return negative|dict(zip(members,outcomes))

def global_bsa(families,reps):
    members=union(families);states=yield from bsa([(i,) for i in members])
    return dict(zip(members,states))

def global_tree(families,reps):
    frontier=[union(families)];state={}
    while frontier:
        values=yield frontier
        following=[]
        for group,positive in zip(frontier,values):
            if not positive:state.update({i:False for i in group})
            elif len(group)==1:state[group[0]]=True
            else:
                middle=len(group)//2;following.extend([group[:middle],group[middle:]])
        frontier=following
    return state

def community(families,reps,all_members):
    samples=[tuple(f) if all_members else (r,) for f,r in zip(families,reps)]
    positive=yield from bsa(samples)
    heavy=tuple(i for f,result in zip(families,positive) if result for i in f)
    observed=yield [(i,) for i in heavy]
    state=dict(zip(heavy,observed))
    light=tuple(i for f,result in zip(families,positive) if not result for i in f)
    # Literal stage13 runs the chosen adaptive engine on remaining members,
    # even when R=M makes their negative state inferable from stage1.
    remaining=yield from bsa([(i,) for i in light])
    state.update(zip(light,remaining));return state

POLICIES={'individual':individual,'family_screen':family_screen,'global_bsa':global_bsa,'global_tree':global_tree,'community_r1':lambda f,r:community(f,r,False),'community_all':lambda f,r:community(f,r,True)}

def execute(arm,families,reps,truth):
    """Reveal only completed OR observations to a policy generator."""
    members=union(families);allowed=set(members);assert tuple(members)==tuple(range(len(truth)))
    assert len(families)==len(reps) and all(r in f for r,f in zip(reps,families))
    policy=POLICIES[arm](families,reps);batches=[]
    try:
        queries=next(policy)
        while True:
            if any(not q or len(set(q))!=len(q) or any(i not in allowed for i in q) for q in queries):raise ValueError('Invalid test pool')
            results=[bool(any(truth[i] for i in q)) for q in queries]
            if queries:batches.append({'queries':[list(q) for q in queries],'outcomes':results})
            queries=policy.send(results)
    except StopIteration as terminal:
        predictions=terminal.value
    if set(predictions)!=set(members):raise ValueError('Policy did not decode every member')
    return {'arm':arm,'batches':batches,'predictions':[bool(predictions[i]) for i in members],'tests':sum(len(b['queries']) for b in batches)}

def rounds(trace,capacity):
    if not isinstance(capacity,int) or capacity<1:raise ValueError('Positive integer test capacity required')
    return sum((len(b['queries'])+capacity-1)//capacity for b in trace['batches'])
