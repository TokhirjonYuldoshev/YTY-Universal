#!/usr/bin/env python3
"""Run actual unittest suite and emit local JUnit evidence. Run only trusted code in isolation."""
import argparse, io, pathlib, platform, sys, time, unittest, xml.etree.ElementTree as ET
sys.dont_write_bytecode=True
class EvidenceResult(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.rows=[];self.starts={}
    def startTest(self,test):
        self.starts[test.id()]=time.monotonic();super().startTest(test)
    def row(self,test,state,detail=''):
        name,sep,method=test.id().rpartition('.');self.rows.append((name,method,state,detail,time.monotonic()-self.starts.get(test.id(),time.monotonic())))
    def addSuccess(self,test):super().addSuccess(test);self.row(test,'PASS')
    def addFailure(self,test,err):super().addFailure(test,err);self.row(test,'failure',self._exc_info_to_string(err,test))
    def addError(self,test,err):super().addError(test,err);self.row(test,'error',self._exc_info_to_string(err,test))
    def addSkip(self,test,reason):super().addSkip(test,reason);self.row(test,'skipped',reason)
    def addExpectedFailure(self,test,err):super().addExpectedFailure(test,err);self.row(test,'skipped','expected failure')
    def addUnexpectedSuccess(self,test):super().addUnexpectedSuccess(test);self.row(test,'failure','unexpected success')
    def addSubTest(self,test,subtest,err):
        super().addSubTest(test,subtest,err)
        if err is not None:self.row(subtest,'failure',self._exc_info_to_string(err,test))
def main():
    p=argparse.ArgumentParser();p.add_argument('--junit',type=pathlib.Path,required=True);args=p.parse_args()
    here=pathlib.Path(__file__).resolve().parent
    suite=unittest.defaultTestLoader.discover(str(here),top_level_dir=str(here));runner=unittest.TextTestRunner(verbosity=2,resultclass=EvidenceResult)
    result=runner.run(suite)
    rows=result.rows;root=ET.Element('testsuite',name='YTY Universal local regression',tests=str(len(rows)),failures=str(sum(x[2]=='failure' for x in rows)),errors=str(sum(x[2]=='error' for x in rows)),skipped=str(sum(x[2]=='skipped' for x in rows)))
    for name,method,state,detail,duration in rows:
        tc=ET.SubElement(root,'testcase',classname=name,name=method,time=f'{max(0,duration):.6f}')
        if state!='PASS':ET.SubElement(tc,state).text=detail
    # Exclusive creation: preserve prior evidence.
    with args.junit.open('xb') as f:ET.ElementTree(root).write(f,encoding='utf-8',xml_declaration=True)
    print(f'Environment: {platform.platform()} / Python {platform.python_version()}')
    print(f'JUnit: {args.junit}; testsRun={result.testsRun}; recorded={len(rows)}; no independent provenance claim')
    return 0 if result.wasSuccessful() and not result.skipped and len(rows)==result.testsRun else 1
if __name__=='__main__':sys.exit(main())
