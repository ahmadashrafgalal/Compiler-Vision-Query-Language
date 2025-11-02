from .lexer import LexicalAnalyser
from .parser import Parser
from .executor import Executor
from .errors import IllegalCharError


def run_vql(fn, text, executor):
    """Runs the full Lexer -> Parser -> Executor pipeline"""
    # 1. Lexer: Text -> Tokens
    lexer = LexicalAnalyser(fn, text)
    tokens, error = lexer.make_tokens()
    if error:
        print(error.as_string())
        return
    
    # 2. Parser: Tokens -> AST
    parser = Parser(tokens)
    parse_res = parser.parse()
    if parse_res.error:
        print(parse_res.error.as_string())
        return
    
    ast_nodes = parse_res.node
    print("\n--- AST ---")
    for node in ast_nodes: print(node)

    # 3. Executor: AST -> Run Vision Code
    executor.run(ast_nodes)


def main():
    print("Welcome to the Vision Query Language (VQL) interpreter.")
    print("Enter your query. Type 'exit' to quit.")

    try:
        executor = Executor()

        while True:
            user_query = input("VQL> ") 
            if user_query.lower() == 'exit':
                break
            if user_query:
                run_vql("<stdin>", user_query, executor)

        print("Goodbye!")

    except Exception as e:
        print(f"A critical error occurred during setup: {e}")


if __name__ == '__main__':
    main()
