##############################0-1型分配整数规划求解算法，用于弹目匹配决策优化。
##############################算法优势：将约束条件
import numpy
import itertools
num_missile=8
num_target=3
value=[[6,0,0],
[10,10,0],
[9,10,0],
[8,8,0],
[7,0,10],
[0,7,9],
[0,0,8],
[0,0,25]]   ###收益列表
demand=[3,2,2]  ###各个目标的需弹量
decision_range=[[0,0,0],
[0,0,0],
[0,0,0],
[0,0,0],
[0,0,0],
[0,0,0],
[0,0,0],
[0,0,0]]   ###空数组
sum=0
esum=0
t=0
elist1=[]
elist2=[]
eesum1=[]
eesum2=[]
eesum3=[]
decision=[[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0]]
for j in range(0,num_target):
    for i in range(0,num_missile):
        if demand[i][j]!=0:
            decision_range[i][j]=1 ###确定取值范围，给出决策空间，减少计算量
            decision[j][i]=decision[i][j]###决策空间，便于计算调整参数
for j in range(0,num_target):
    for i in range(0,num_missile):            
        if decision[j][i]==1:###如果决策空间为1，说明该子弹可以打击该目标    
            print(decision[:][:])#####转换决策空间，便于计算调整参数
            elist1.append(j)
            elist2.append(i)
            print(elist1[:],elist2[:])######获得能够用于攻击子弹和目标编号
############################################################################################

################################################################################################
###########列举具体目标可行的子弹组合方案，多个目标情况下子弹可能重复出现
###################使用了itertools.combinations函数

numbers1=[0,1,2,3,4]#####################省略了目标编号
combinations1=itertools.combinations(numbers1,3)
for comb1 in combinations1:
    t=set(comb1)
    eesum1.append(t)
numbers2=[1,2,3,5]
combinations2=itertools.combinations(numbers2,2)
for comb2 in combinations2:
    t = set(comb2)
    eesum2.append(t)
numbers3=[4,5,6,7]
combinations3=itertools.combinations(numbers3,2)
for comb3 in combinations3:
    t = set(comb3)
    eesum3.append(t)
###################################################################################################
combinations01=list(itertools.product(eesum1,eesum2,eesum3))###选定在目标被打击的情况下，确保子弹不重复。使用了itertool.product函数
ffsum01=[]
for combo01 in combinations01:
    a=combo01[0]|combo01[1]|combo01[2]
    if len(a)==7:
        ffsum01.append(combo01)
print(ffsum01[:])#############所有子弹不重复，且满足各个目标耗弹量情况下的所有可行方案

###################################################################################################
############在所有可行方案中，选取最大化收益打击方案。
xx=0
resultset=()
for set01 in ffsum01:
    t=0##########目标编号
    tt=0
    for set02 in set01:
        sset=set02
        for m in sset:
            tt=tt+decision[t][m]*demand[m][t]
        t=t+1
    print(tt)
    if tt>xx:
        xx=tt
        resultset=set01
print(resultset)#########最大化收益方案
print(xx)##########最大化收益，最终解。
##################################################################################################
