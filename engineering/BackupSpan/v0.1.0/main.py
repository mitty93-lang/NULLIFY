# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""BackupSpan | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
Find the longest gap in backup coverage. Input [start,end,list of successful timestamps] in integer time units. Output [duration,left,right]. Earliest tie wins."""
import json,sys

def solve(x):

 a,b,t=x
 if type(t)!=list or any(type(i)!=int for i in [a,b]+t) or b<=a or any(not a<=i<=b for i in t):raise ValueError
 z=sorted(set([a,b]+t))
 return max(([j-i,i,j] for i,j in zip(z,z[1:])),key=lambda row:row[0])

if __name__=='__main__':
 print('Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY',file=sys.stderr)
 try:print(json.dumps(solve(json.load(sys.stdin)),allow_nan=False))
 except (KeyError,IndexError,ValueError,TypeError,OverflowError):sys.exit("Invalid input")
