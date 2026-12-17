import pickle,sys,bisect
A=pickle.load(open('work/dis.pkl','rb')); K=[a[0] for a in A]
def pr(s,e):
    i=bisect.bisect_left(K,s)
    while A[i][0]<e:
        if A[i][1]!='int3': print('%x %s %s'%A[i][:3])
        i+=1
for x in sys.argv[1:]:
    s,e=[int(v,16) for v in x.split('-')]; print('=====',x); pr(s,e)
