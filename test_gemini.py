
from gemini_service import generate_gemini_response

try:
    answer = generate_gemini_response(
        "Explain Artificial Intelligence in two simple sentences."
    )

    print("\nGEMINI CONNECTION SUCCESSFUL!")
    print("--------------------------------")
    print(answer)

except Exception as e:
    print("\nGEMINI CONNECTION FAILED!")
    print(str(e))
