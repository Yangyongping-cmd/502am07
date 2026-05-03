import ast
import sys
import time
import traceback
from typing import Dict, Any, Optional, Callable, List, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
from multiprocessing import Process, Queue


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
    CONSTANT = "constant"
    ARITHMETIC = "arithmetic"
    COMPARISON = "comparison"
    BOOLEAN_LOGIC = "boolean_logic"


@dataclass
class CodeAnalysis:
    features: List[CodeFeature] = field(default_factory=list)
    function_names: List[str] = field(default_factory=list)
    has_recursion: bool = False
    has_iteration: bool = False
    has_decorator: bool = False
    complexity_estimate: str = "O(1)"
    complexity_score: float = 1.0
    line_count: int = 0
    ast_valid: bool = False
    validation_errors: List[str] = field(default_factory=list)


@dataclass
class ExecutionResult:
    success: bool
    return_value: Any = None
    error_message: str = None
    execution_time: float = 0.0
    output: str = ""
    analysis: CodeAnalysis = None
    timed_out: bool = False
    memory_exceeded: bool = False


class ASTWhitelist:
    ALLOWED_MODULES = {
        'math',
    }
    
    ALLOWED_NODE_TYPES: Set[type] = {
        ast.Module,
        ast.FunctionDef,
        ast.arguments,
        ast.arg,
        ast.Return,
        ast.Assign,
        ast.AugAssign,
        ast.Expr,
        ast.If,
        ast.IfExp,
        ast.For,
        ast.While,
        ast.Break,
        ast.Continue,
        ast.Pass,
        ast.Compare,
        ast.BoolOp,
        ast.BinOp,
        ast.UnaryOp,
        ast.Num,
        ast.Str,
        ast.Constant,
        ast.Name,
        ast.NameConstant,
        ast.List,
        ast.Tuple,
        ast.Dict,
        ast.Set,
        ast.ListComp,
        ast.SetComp,
        ast.DictComp,
        ast.GeneratorExp,
        ast.Lambda,
        ast.Call,
        ast.Attribute,
        ast.Subscript,
        ast.Slice,
        ast.Index,
        ast.keyword,
        ast.JoinedStr,
        ast.FormattedValue,
        ast.Load,
        ast.Store,
        ast.Del,
        ast.And,
        ast.Or,
        ast.Not,
        ast.Add,
        ast.Sub,
        ast.Mult,
        ast.Div,
        ast.FloorDiv,
        ast.Mod,
        ast.Pow,
        ast.LShift,
        ast.RShift,
        ast.BitOr,
        ast.BitXor,
        ast.BitAnd,
        ast.MatMult,
        ast.Invert,
        ast.UAdd,
        ast.USub,
        ast.Eq,
        ast.NotEq,
        ast.Lt,
        ast.LtE,
        ast.Gt,
        ast.GtE,
        ast.Is,
        ast.IsNot,
        ast.In,
        ast.NotIn,
        ast.comprehension,
    }
    
    DANGEROUS_NODE_TYPES: Set[type] = {
        ast.Import,
        ast.ImportFrom,
        ast.Global,
        ast.Nonlocal,
        ast.ClassDef,
        ast.AsyncFunctionDef,
        ast.AsyncFor,
        ast.AsyncWith,
        ast.Await,
        ast.Yield,
        ast.YieldFrom,
        ast.Try,
        ast.ExceptHandler,
        ast.Raise,
        ast.Assert,
        ast.With,
        ast.Delete,
        ast.Starred,
        ast.NamedExpr,
    }
    
    ALLOWED_BUILTINS = {
        'abs', 'all', 'any', 'bin', 'bool', 'chr', 'complex',
        'dict', 'divmod', 'enumerate', 'float', 'format', 'frozenset',
        'hex', 'int', 'len', 'list', 'map', 'max', 'min', 'oct',
        'ord', 'pow', 'range', 'reversed', 'round', 'set', 'sorted',
        'str', 'sum', 'tuple', 'type', 'zip', 'filter',
    }
    
    DANGEROUS_NAMES = {
        '__import__', 'eval', 'exec', 'compile', 'open', 'input',
        'print', 'globals', 'locals', 'vars', 'dir', 'getattr',
        'setattr', 'delattr', 'hasattr', 'importlib', '__builtins__',
        'sys', 'os', 'subprocess', 'shutil', 'socket', 'requests',
        'urllib', 'http', 'ftplib', 'reload', '__loader__', '__spec__',
        'breakpoint', 'help', 'exit', 'quit', 'copyright', 'license',
        'credits', '__file__', '__name__', '__doc__', '__package__',
    }


class ASTValidator(ast.NodeVisitor):
    def __init__(self):
        self.errors: List[str] = []
        self.whitelist = ASTWhitelist()
    
    def validate(self, tree: ast.AST) -> Tuple[bool, List[str]]:
        self.errors = []
        self.visit(tree)
        return len(self.errors) == 0, self.errors
    
    def generic_visit(self, node: ast.AST):
        node_type = type(node)
        
        if node_type in self.whitelist.DANGEROUS_NODE_TYPES:
            self.errors.append(
                f"禁止使用的节点类型: {node_type.__name__} "
                f"在第 {getattr(node, 'lineno', '?')} 行"
            )
            return
        
        if node_type not in self.whitelist.ALLOWED_NODE_TYPES:
            self.errors.append(
                f"不允许的节点类型: {node_type.__name__} "
                f"在第 {getattr(node, 'lineno', '?')} 行"
            )
            return
        
        for child in ast.iter_child_nodes(node):
            self.visit(child)
    
    def visit_Name(self, node: ast.Name):
        if isinstance(node.ctx, ast.Load):
            if node.id in self.whitelist.DANGEROUS_NAMES:
                self.errors.append(
                    f"禁止使用的名称: '{node.id}' "
                    f"在第 {node.lineno} 行"
                )
            elif node.id not in self.whitelist.ALLOWED_BUILTINS:
                pass
        
        self.generic_visit(node)
    
    def visit_Call(self, node: ast.Call):
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
            if func_name in self.whitelist.DANGEROUS_NAMES:
                self.errors.append(
                    f"禁止调用的函数: '{func_name}' "
                    f"在第 {node.lineno} 行"
                )
        
        self.generic_visit(node)
    
    def visit_Attribute(self, node: ast.Attribute):
        if isinstance(node.value, ast.Name):
            if node.value.id in self.whitelist.DANGEROUS_NAMES:
                self.errors.append(
                    f"禁止访问的属性: '{node.value.id}.{node.attr}' "
                    f"在第 {node.lineno} 行"
                )
        
        self.generic_visit(node)


class AdvancedCodeAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.function_names: List[str] = []
        self.has_recursion: bool = False
        self.has_iteration: bool = False
        self.has_decorator: bool = False
        self.has_lambda: bool = False
        self.has_list_comp: bool = False
        self.has_generator: bool = False
        self.has_metaclass: bool = False
        self.has_closure: bool = False
        self.has_builtin_high_order: bool = False
        self.has_constant: bool = True
        self.has_arithmetic: bool = False
        self.has_comparison: bool = False
        self.has_boolean: bool = False
        
        self.nested_loops: int = 0
        self._current_loop_depth: int = 0
        self._current_function: Optional[str] = None
        self._functions: set = set()
        
        self._loop_count: int = 0
        self._recursion_depth: int = 0
    
    def analyze(self, tree: ast.AST) -> CodeAnalysis:
        self.visit(tree)
        
        analysis = CodeAnalysis()
        analysis.function_names = self.function_names.copy()
        analysis.has_recursion = self.has_recursion
        analysis.has_iteration = self.has_iteration
        analysis.has_decorator = self.has_decorator
        
        if self.has_recursion and self.has_iteration:
            analysis.features.append(CodeFeature.RECURSION_AND_ITERATION)
        elif self.has_recursion:
            analysis.features.append(CodeFeature.RECURSION)
        elif self.has_iteration:
            analysis.features.append(CodeFeature.ITERATION)
        elif self.has_constant and not self.has_iteration and not self.has_recursion:
            analysis.features.append(CodeFeature.CONSTANT)
        
        if self.has_decorator:
            analysis.features.append(CodeFeature.DECORATOR)
        if self.has_lambda:
            analysis.features.append(CodeFeature.LAMBDA)
        if self.has_list_comp:
            analysis.features.append(CodeFeature.LIST_COMPREHENSION)
        if self.has_generator:
            analysis.features.append(CodeFeature.GENERATOR)
        if self.has_metaclass:
            analysis.features.append(CodeFeature.METACLASS)
        if self.has_closure:
            analysis.features.append(CodeFeature.CLOSURE)
        if self.has_builtin_high_order:
            analysis.features.append(CodeFeature.BUILTIN_HIGH_ORDER)
        if self.has_arithmetic:
            analysis.features.append(CodeFeature.ARITHMETIC)
        if self.has_comparison:
            analysis.features.append(CodeFeature.COMPARISON)
        if self.has_boolean:
            analysis.features.append(CodeFeature.BOOLEAN_LOGIC)
        
        complexity, score = self._calculate_complexity()
        analysis.complexity_estimate = complexity
        analysis.complexity_score = score
        
        return analysis
    
    def _calculate_complexity(self) -> Tuple[str, float]:
        if self.nested_loops >= 3:
            return "O(n^3)", 8.0
        elif self.nested_loops >= 2:
            return "O(n^2)", 4.0
        elif self.has_iteration or self.has_recursion:
            if self.has_recursion and self._recursion_depth > 2:
                return "O(n log n)", 2.5
            return "O(n)", 2.0
        else:
            return "O(1)", 1.0
    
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
    
    def visit_For(self, node: ast.For):
        self.has_iteration = True
        self.has_constant = False
        self._loop_count += 1
        self._current_loop_depth += 1
        self.nested_loops = max(self.nested_loops, self._current_loop_depth)
        self.generic_visit(node)
        self._current_loop_depth -= 1
    
    def visit_While(self, node: ast.While):
        self.has_iteration = True
        self.has_constant = False
        self._loop_count += 1
        self._current_loop_depth += 1
        self.nested_loops = max(self.nested_loops, self._current_loop_depth)
        self.generic_visit(node)
        self._current_loop_depth -= 1
    
    def visit_Call(self, node: ast.Call):
        if isinstance(node.func, ast.Name):
            if node.func.id == self._current_function:
                self.has_recursion = True
                self.has_constant = False
                self._recursion_depth += 1
            if node.func.id in ['map', 'filter', 'reduce']:
                self.has_builtin_high_order = True
                self.has_constant = False
        
        self.generic_visit(node)
    
    def visit_Lambda(self, node: ast.Lambda):
        self.has_lambda = True
        self.generic_visit(node)
    
    def visit_ListComp(self, node: ast.ListComp):
        self.has_list_comp = True
        self.has_iteration = True
        self.has_constant = False
        self.generic_visit(node)
    
    def visit_SetComp(self, node: ast.SetComp):
        self.has_list_comp = True
        self.has_iteration = True
        self.has_constant = False
        self.generic_visit(node)
    
    def visit_DictComp(self, node: ast.DictComp):
        self.has_list_comp = True
        self.has_iteration = True
        self.has_constant = False
        self.generic_visit(node)
    
    def visit_GeneratorExp(self, node: ast.GeneratorExp):
        self.has_generator = True
        self.has_iteration = True
        self.has_constant = False
        self.generic_visit(node)
    
    def visit_BinOp(self, node: ast.BinOp):
        self.has_arithmetic = True
        self.generic_visit(node)
    
    def visit_UnaryOp(self, node: ast.UnaryOp):
        self.has_arithmetic = True
        self.generic_visit(node)
    
    def visit_Compare(self, node: ast.Compare):
        self.has_comparison = True
        self.generic_visit(node)
    
    def visit_BoolOp(self, node: ast.BoolOp):
        self.has_boolean = True
        self.generic_visit(node)
    
    def visit_ClassDef(self, node: ast.ClassDef):
        for keyword in node.keywords:
            if keyword.arg == 'metaclass':
                self.has_metaclass = True
        
        for base in node.bases:
            if isinstance(base, ast.Name) and 'type' in base.id.lower():
                self.has_metaclass = True
        
        self.generic_visit(node)


class SecureCodeSandbox:
    SAFE_GLOBALS = {
        '__builtins__': {
            'abs': abs, 'all': all, 'any': any, 'bin': bin, 'bool': bool,
            'chr': chr, 'complex': complex, 'dict': dict, 'divmod': divmod,
            'enumerate': enumerate, 'float': float, 'format': format,
            'frozenset': frozenset, 'hex': hex, 'int': int, 'len': len,
            'list': list, 'map': map, 'max': max, 'min': min, 'oct': oct,
            'ord': ord, 'pow': pow, 'range': range, 'reversed': reversed,
            'round': round, 'set': set, 'sorted': sorted, 'str': str,
            'sum': sum, 'tuple': tuple, 'type': type, 'zip': zip,
            'filter': filter,
        }
    }
    
    def __init__(self, timeout: float = 3.0, max_memory_mb: int = 128,
                 max_recursion: int = 50):
        self.timeout = timeout
        self.max_memory_mb = max_memory_mb
        self.max_recursion = max_recursion
        self._validator = ASTValidator()
        self._analyzer = AdvancedCodeAnalyzer()
    
    def analyze(self, code: str) -> CodeAnalysis:
        analysis = CodeAnalysis()
        analysis.line_count = len(code.split('\n'))
        
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            analysis.validation_errors = [f"语法错误: {e}"]
            return analysis
        
        is_valid, errors = self._validator.validate(tree)
        analysis.ast_valid = is_valid
        analysis.validation_errors = errors
        
        if is_valid:
            advanced_analysis = self._analyzer.analyze(tree)
            analysis.features = advanced_analysis.features
            analysis.function_names = advanced_analysis.function_names
            analysis.has_recursion = advanced_analysis.has_recursion
            analysis.has_iteration = advanced_analysis.has_iteration
            analysis.has_decorator = advanced_analysis.has_decorator
            analysis.complexity_estimate = advanced_analysis.complexity_estimate
            analysis.complexity_score = advanced_analysis.complexity_score
        
        return analysis
    
    def execute(self, code: str, function_name: str = None,
                context: Dict[str, Any] = None) -> ExecutionResult:
        start_time = time.time()
        
        analysis = self.analyze(code)
        
        result = ExecutionResult(
            success=False,
            analysis=analysis,
            execution_time=0.0
        )
        
        if not analysis.ast_valid:
            result.error_message = "AST验证失败: " + "; ".join(analysis.validation_errors)
            return result
        
        try:
            from multiprocessing import Process, Queue
            import queue
            
            result_queue = Queue()
            
            p = Process(
                target=self._execute_in_process,
                args=(code, function_name, context, result_queue, self.max_recursion)
            )
            p.daemon = True
            p.start()
            
            p.join(timeout=self.timeout)
            
            if p.is_alive():
                p.terminate()
                p.join(timeout=1.0)
                result.timed_out = True
                result.error_message = f"执行超时 (超过 {self.timeout} 秒)"
            else:
                try:
                    process_result = result_queue.get(timeout=0.5)
                    result.success = process_result.get('success', False)
                    result.return_value = process_result.get('return_value')
                    result.error_message = process_result.get('error_message')
                    result.output = process_result.get('output', '')
                except queue.Empty:
                    result.error_message = "无法获取执行结果"
            
        except Exception as e:
            result.error_message = f"执行错误: {type(e).__name__}: {e}"
        
        result.execution_time = time.time() - start_time
        return result
    
    def _execute_in_process(self, code: str, function_name: str,
                            context: Dict[str, Any], result_queue: Queue,
                            max_recursion: int):
        try:
            import sys
            import io
            import traceback
            
            original_recursion = sys.getrecursionlimit()
            sys.setrecursionlimit(max_recursion)
            
            output_buffer = io.StringIO()
            
            safe_globals = self.SAFE_GLOBALS.copy()
            
            if context:
                for key, value in context.items():
                    if not key.startswith('__'):
                        safe_globals[key] = value
            
            try:
                compiled_code = compile(code, '<sandbox>', 'exec')
                
                exec(compiled_code, safe_globals)
                
                return_value = None
                if function_name and function_name in safe_globals:
                    func = safe_globals[function_name]
                    if callable(func):
                        return_value = func()
                
                result_queue.put({
                    'success': True,
                    'return_value': return_value,
                    'output': output_buffer.getvalue()
                })
                
            except RecursionError as e:
                result_queue.put({
                    'success': False,
                    'error_message': f"递归溢出: {str(e)}",
                    'output': traceback.format_exc()
                })
            except Exception as e:
                result_queue.put({
                    'success': False,
                    'error_message': f"{type(e).__name__}: {str(e)}",
                    'output': traceback.format_exc()
                })
            finally:
                sys.setrecursionlimit(original_recursion)
                output_buffer.close()
                
        except Exception as e:
            result_queue.put({
                'success': False,
                'error_message': f"进程执行错误: {str(e)}"
            })


secure_sandbox = SecureCodeSandbox()
