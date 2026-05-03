import sys
import ast
import traceback
import threading
from typing import Dict, Any, Optional, Callable, List
from dataclasses import dataclass, field
from enum import Enum


class CodeFeature(Enum):
    RECURSION = "recursion"
    ITERATION = "iteration"
    RECURSION_AND_ITERATION = "recursion_and_iteration"
    DECORATOR = "decorator"
    LAMBDA = "lambda"
    LIST_COMPREHENSION = "list_comprehension"
    GENERATOR = "generator"
    METACLASS = "metaclass"
    CLOSURE = "closure"
    BUILTIN_HIGH_ORDER = "builtin_high_order"


@dataclass
class CodeAnalysis:
    features: List[CodeFeature] = field(default_factory=list)
    function_names: List[str] = field(default_factory=list)
    has_recursion: bool = False
    has_iteration: bool = False
    has_decorator: bool = False
    complexity_estimate: str = "O(1)"
    line_count: int = 0


@dataclass
class ExecutionResult:
    success: bool
    return_value: Any = None
    error_message: str = None
    execution_time: float = 0.0
    output: str = ""
    analysis: CodeAnalysis = None


class CodeSandbox:
    SAFE_BUILTINS = {
        'abs': abs, 'all': all, 'any': any, 'bin': bin, 'bool': bool,
        'chr': chr, 'complex': complex, 'divmod': divmod, 'enumerate': enumerate,
        'float': float, 'format': format, 'hex': hex, 'int': int, 'len': len,
        'list': list, 'map': map, 'max': max, 'min': min, 'oct': oct,
        'ord': ord, 'pow': pow, 'range': range, 'reversed': reversed,
        'round': round, 'sorted': sorted, 'str': str, 'sum': sum, 'tuple': tuple,
        'type': type, 'zip': zip, 'filter': filter,
    }
    
    DANGEROUS_NAMES = {
        '__import__', 'eval', 'exec', 'compile', 'open', 'input', 'print',
        'globals', 'locals', 'vars', 'dir', 'getattr', 'setattr', 'delattr',
        'hasattr', 'importlib', '__builtins__', 'sys', 'os', 'subprocess',
        'shutil', 'socket', 'requests', 'urllib', 'http', 'ftplib',
        '__import__', 'reload', '__loader__', '__spec__'
    }
    
    def __init__(self, timeout: float = 5.0, max_recursion: int = 100):
        self.timeout = timeout
        self.max_recursion = max_recursion
        self._execution_result: Optional[ExecutionResult] = None
    
    def analyze_code(self, code: str) -> CodeAnalysis:
        analysis = CodeAnalysis()
        analysis.line_count = len(code.split('\n'))
        
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return analysis
        
        analyzer = _CodeAnalyzer()
        analyzer.visit(tree)
        
        analysis.function_names = analyzer.function_names
        analysis.has_recursion = analyzer.has_recursion
        analysis.has_iteration = analyzer.has_iteration
        analysis.has_decorator = analyzer.has_decorator
        
        if analyzer.has_recursion and analyzer.has_iteration:
            analysis.features.append(CodeFeature.RECURSION_AND_ITERATION)
        elif analyzer.has_recursion:
            analysis.features.append(CodeFeature.RECURSION)
        elif analyzer.has_iteration:
            analysis.features.append(CodeFeature.ITERATION)
        
        if analyzer.has_decorator:
            analysis.features.append(CodeFeature.DECORATOR)
        if analyzer.has_lambda:
            analysis.features.append(CodeFeature.LAMBDA)
        if analyzer.has_list_comp:
            analysis.features.append(CodeFeature.LIST_COMPREHENSION)
        if analyzer.has_generator:
            analysis.features.append(CodeFeature.GENERATOR)
        if analyzer.has_metaclass:
            analysis.features.append(CodeFeature.METACLASS)
        if analyzer.has_closure:
            analysis.features.append(CodeFeature.CLOSURE)
        if analyzer.has_builtin_high_order:
            analysis.features.append(CodeFeature.BUILTIN_HIGH_ORDER)
        
        analysis.complexity_estimate = self._estimate_complexity(analyzer)
        
        return analysis
    
    def _estimate_complexity(self, analyzer: '_CodeAnalyzer') -> str:
        if analyzer.nested_loops >= 3:
            return "O(n^3)"
        elif analyzer.nested_loops >= 2:
            return "O(n^2)"
        elif analyzer.has_iteration or analyzer.has_recursion:
            return "O(n)"
        else:
            return "O(1)"
    
    def execute(self, code: str, context: Dict[str, Any] = None, 
                function_name: str = None) -> ExecutionResult:
        import time
        
        analysis = self.analyze_code(code)
        
        safe_context = self._create_safe_context(context)
        
        result = ExecutionResult(success=False, analysis=analysis)
        
        def run_code():
            nonlocal result
            start_time = time.time()
            
            try:
                original_recursion_limit = sys.getrecursionlimit()
                sys.setrecursionlimit(self.max_recursion)
                
                exec(code, safe_context)
                
                if function_name and function_name in safe_context:
                    func = safe_context[function_name]
                    if callable(func):
                        return_value = func()
                        result.return_value = return_value
                
                result.success = True
                
                sys.setrecursionlimit(original_recursion_limit)
                
            except RecursionError as e:
                result.error_message = f"递归溢出: {str(e)}"
            except Exception as e:
                result.error_message = f"{type(e).__name__}: {str(e)}"
                result.output = traceback.format_exc()
            finally:
                result.execution_time = time.time() - start_time
        
        thread = threading.Thread(target=run_code)
        thread.daemon = True
        
        start_time = time.time()
        thread.start()
        thread.join(timeout=self.timeout)
        
        if thread.is_alive():
            result.success = False
            result.error_message = f"执行超时 (超过 {self.timeout} 秒)"
            result.execution_time = time.time() - start_time
        
        return result
    
    def _create_safe_context(self, user_context: Dict[str, Any] = None) -> Dict[str, Any]:
        context = {
            '__builtins__': self.SAFE_BUILTINS.copy(),
        }
        
        if user_context:
            for key, value in user_context.items():
                if key not in self.DANGEROUS_NAMES and not key.startswith('__'):
                    context[key] = value
        
        return context
    
    def extract_function(self, code: str, function_name: str) -> Optional[Callable]:
        analysis = self.analyze_code(code)
        if function_name not in analysis.function_names:
            return None
        
        context = self._create_safe_context()
        try:
            exec(code, context)
            if function_name in context and callable(context[function_name]):
                return context[function_name]
        except:
            pass
        
        return None


class _CodeAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.function_names = []
        self.has_recursion = False
        self.has_iteration = False
        self.has_decorator = False
        self.has_lambda = False
        self.has_list_comp = False
        self.has_generator = False
        self.has_metaclass = False
        self.has_closure = False
        self.has_builtin_high_order = False
        self.nested_loops = 0
        self._current_loop_depth = 0
        self._current_function = None
        self._functions = set()
    
    def visit_FunctionDef(self, node: ast.FunctionDef):
        self.function_names.append(node.name)
        self._functions.add(node.name)
        self._current_function = node.name
        
        if node.decorator_list:
            self.has_decorator = True
        
        for body_node in node.body:
            if isinstance(body_node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.has_closure = True
        
        self.generic_visit(node)
        self._current_function = None
    
    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        self.visit_FunctionDef(node)
    
    def visit_For(self, node: ast.For):
        self.has_iteration = True
        self._current_loop_depth += 1
        self.nested_loops = max(self.nested_loops, self._current_loop_depth)
        self.generic_visit(node)
        self._current_loop_depth -= 1
    
    def visit_While(self, node: ast.While):
        self.has_iteration = True
        self._current_loop_depth += 1
        self.nested_loops = max(self.nested_loops, self._current_loop_depth)
        self.generic_visit(node)
        self._current_loop_depth -= 1
    
    def visit_Call(self, node: ast.Call):
        if isinstance(node.func, ast.Name):
            if node.func.id == self._current_function:
                self.has_recursion = True
            if node.func.id in ['map', 'filter', 'reduce']:
                self.has_builtin_high_order = True
        
        self.generic_visit(node)
    
    def visit_Lambda(self, node: ast.Lambda):
        self.has_lambda = True
        self.generic_visit(node)
    
    def visit_ListComp(self, node: ast.ListComp):
        self.has_list_comp = True
        self.has_iteration = True
        self.generic_visit(node)
    
    def visit_SetComp(self, node: ast.SetComp):
        self.has_list_comp = True
        self.has_iteration = True
        self.generic_visit(node)
    
    def visit_DictComp(self, node: ast.DictComp):
        self.has_list_comp = True
        self.has_iteration = True
        self.generic_visit(node)
    
    def visit_GeneratorExp(self, node: ast.GeneratorExp):
        self.has_generator = True
        self.has_iteration = True
        self.generic_visit(node)
    
    def visit_ClassDef(self, node: ast.ClassDef):
        for keyword in node.keywords:
            if keyword.arg == 'metaclass':
                self.has_metaclass = True
        
        for base in node.bases:
            if isinstance(base, ast.Name) and 'type' in base.id.lower():
                self.has_metaclass = True
        
        self.generic_visit(node)


code_sandbox = CodeSandbox()
