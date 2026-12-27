# Check the drafted questions

For each line, open the link and watch that stretch.

- The answer is there: tick it.
- The times are wrong, or the wording is not how you would ask: edit `eval/testset.draft.jsonl`.
- The question is bad: delete its line there.
- "None should answer this": tick it if you agree the lectures never explain it.

Change the wording of some to your own, especially the Hindi and Hinglish ones.
When finished, rename `testset.draft.jsonl` to `testset.jsonl`.

- [ ] **1. how many neurons are in the input layer and why that number?** (english)
  [What is a neural network, 2:28 to 3:14](https://youtu.be/aircAruvnKk?t=148) · expect: "784 neurons in total"
- [ ] **2. what does a neuron's activation mean?** (english)
  [What is a neural network, 2:28 to 4:03](https://youtu.be/aircAruvnKk?t=148) · expect: "is called its activation"
- [ ] **3. why do we expect the hidden layers to help in recognising digits?** (english)
  [What is a neural network, 5:36 to 7:08](https://youtu.be/aircAruvnKk?t=336) · expect: "piece together various components"
- [ ] **4. what is the job of the sigmoid function?** (english)
  [What is a neural network, 10:18 to 11:06](https://youtu.be/aircAruvnKk?t=618) · expect: "squishes the real number line"
- [ ] **5. how many weights and biases does this network have in total?** (english)
  [What is a neural network, 11:54 to 12:42](https://youtu.be/aircAruvnKk?t=714) · expect: "13,000 total weights"
- [ ] **6. how is the cost of one training example calculated?** (english)
  [Gradient descent, 2:48 to 4:56](https://youtu.be/IHZwWFHWa-w?t=168) · expect: "add up the squares of the differences"
- [ ] **7. why does a smaller slope automatically give smaller steps?** (english)
  [Gradient descent, 5:54 to 6:55](https://youtu.be/IHZwWFHWa-w?t=354) · expect: "step sizes proportional to the slope"
- [ ] **8. what does the gradient of a function tell you?** (english)
  [Gradient descent, 6:55 to 7:47](https://youtu.be/IHZwWFHWa-w?t=415) · expect: "direction of steepest ascent"
- [ ] **9. how accurate is the plain network on images it has never seen?** (english)
  [Gradient descent, 12:42 to 13:36](https://youtu.be/IHZwWFHWa-w?t=762) · expect: "96% of the new images"
- [ ] **10. what happens if you give the trained network a random noise image?** (english)
  [Gradient descent, 14:42 to 15:38](https://youtu.be/IHZwWFHWa-w?t=882) · expect: "input a random image"
- [ ] **11. what happened when the labels of the training data were shuffled?** (english)
  [Gradient descent, 17:31 to 19:08](https://youtu.be/IHZwWFHWa-w?t=1051) · expect: "shuffled all the labels"
- [ ] **12. which three things can be changed to increase a neuron's activation?** (english)
  [Backpropagation, 4:04 to 5:38](https://youtu.be/Ilg3gGewQ5U?t=244) · expect: "three different avenues"
- [ ] **13. what does neurons that fire together wire together refer to?** (english)
  [Backpropagation, 5:38 to 6:25](https://youtu.be/Ilg3gGewQ5U?t=338) · expect: "Hebbian theory"
- [ ] **14. why are mini-batches used instead of the whole dataset?** (english)
  [Backpropagation, 8:49 to 10:25](https://youtu.be/Ilg3gGewQ5U?t=529) · expect: "mini-batches"
- [ ] **15. what is the derivative of the cost with respect to the last activation?** (english)
  [Backpropagation calculus, 3:50 to 4:37](https://youtu.be/tIeHLnjs5U8?t=230) · expect: "2(a(L)-y)"
- [ ] **16. what changes in the calculus when a layer has more than one neuron?** (english)
  [Backpropagation calculus, 8:28 to 9:15](https://youtu.be/tIeHLnjs5U8?t=508) · expect: "multiple different paths"
- [ ] **17. what do the letters in GPT stand for?** (english)
  [Transformers, 0:00 to 0:54](https://youtu.be/wjZofJX0v4M?t=0) · expect: "Generative Pretrained Transformer"
- [ ] **18. what does the temperature setting change in the model's output?** (english)
  [Transformers, 23:46 to 25:19](https://youtu.be/wjZofJX0v4M?t=1426) · expect: "temperature"
- [ ] **19. why are later words not allowed to affect earlier words?** (english)
  [Attention, 11:42 to 12:31](https://youtu.be/eMlx5fFNoYc?t=702) · expect: "give away the answer"
- [ ] **20. how many attention heads does GPT-3 use in one block?** (english)
  [Attention, 20:19 to 21:05](https://youtu.be/eMlx5fFNoYc?t=1219) · expect: "96 attention heads"
- [ ] **21. bias ka kya kaam hota hai?** (hindi)
  [What is a neural network, 10:18 to 11:54](https://youtu.be/aircAruvnKk?t=618) · expect: "That additional number is called the bias"
- [ ] **22. ReLU kya hai aur sigmoid ki jagah kyun use hota hai?** (hindi)
  [What is a neural network, 17:23 to 18:25](https://youtu.be/aircAruvnKk?t=1043) · expect: "ReLU"
- [ ] **23. gradient descent kya hota hai?** (hindi)
  [Gradient descent, 9:50 to 10:40](https://youtu.be/IHZwWFHWa-w?t=590) · expect: "is called gradient descent"
- [ ] **24. network ke weights shuru mein kaise set karte hain?** (hindi)
  [Gradient descent, 2:48 to 3:56](https://youtu.be/IHZwWFHWa-w?t=168) · expect: "totally randomly"
- [ ] **25. backpropagation karta kya hai?** (hindi)
  [Backpropagation, 10:25 to 11:14](https://youtu.be/Ilg3gGewQ5U?t=625) · expect: "how a single training example would like to nudge"
- [ ] **26. stochastic gradient descent kya hai?** (hindi)
  [Backpropagation, 8:49 to 11:14](https://youtu.be/Ilg3gGewQ5U?t=529) · expect: "stochastic gradient descent"
- [ ] **27. chain rule ka yahan kya use hai?** (hindi)
  [Backpropagation calculus, 3:04 to 3:50](https://youtu.be/tIeHLnjs5U8?t=184) · expect: "This right here is the chain rule"
- [ ] **28. token kya hota hai?** (hindi)
  [Transformers, 2:35 to 3:26](https://youtu.be/wjZofJX0v4M?t=155) · expect: "These pieces are called tokens"
- [ ] **29. softmax function kya karta hai?** (hindi)
  [Transformers, 22:06 to 23:46](https://youtu.be/wjZofJX0v4M?t=1326) · expect: "Softmax is the standard way"
- [ ] **30. masking kyun karte hain attention mein?** (hindi)
  [Attention, 11:42 to 12:31](https://youtu.be/eMlx5fFNoYc?t=702) · expect: "This process is called masking"
- [ ] **31. how is a query vector different from a key vector?** (comparison)
  [Attention, 6:18 to 8:37](https://youtu.be/eMlx5fFNoYc?t=378) · expect: "keys as potentially answering the queries"
- [ ] **32. what is the difference between self-attention and cross-attention?** (comparison)
  [Attention, 17:58 to 19:32](https://youtu.be/eMlx5fFNoYc?t=1078) · expect: "cross-attention"
- [ ] **33. how is the embedding matrix different from the unembedding matrix?** (comparison)
  [Transformers, 20:25 to 22:55](https://youtu.be/wjZofJX0v4M?t=1225) · expect: "just with the order swapped"
- [ ] **34. how do artificial neurons differ from biological ones in their activations?** (comparison)
  [Gradient descent, 9:50 to 10:40](https://youtu.be/IHZwWFHWa-w?t=590) · expect: "the way biological neurons are"
- [ ] **35. how many dimensions do they have in GPT-3?** (followup)
  [Transformers, 13:39 to 14:28](https://youtu.be/wjZofJX0v4M?t=819) · expect: "12,288 dimensions"
  Asked after: "what are word embeddings?"
- [ ] **36. why is it divided by a square root?** (followup)
  [Attention, 10:10 to 10:57](https://youtu.be/eMlx5fFNoYc?t=610) · expect: "square root"
  Asked after: "how is the attention pattern computed?"
- [ ] **37. where does the backwards part come in?** (followup)
  [Backpropagation, 8:01 to 8:49](https://youtu.be/Ilg3gGewQ5U?t=481) · expect: "idea of propagating backwards"
  Asked after: "what should happen to the second to last layer?"
- [ ] **38. how does a convolutional layer work?** (unanswerable)
  None of the six lectures should answer this.
- [ ] **39. what is dropout and when should I use it?** (unanswerable)
  None of the six lectures should answer this.
- [ ] **40. how does the Adam optimizer work?** (unanswerable)
  None of the six lectures should answer this.
- [ ] **41. what is an LSTM?** (unanswerable)
  None of the six lectures should answer this.
- [ ] **42. how do I write this network in PyTorch?** (unanswerable)
  None of the six lectures should answer this.
- [ ] **43. random forest kaise kaam karta hai?** (unanswerable)
  None of the six lectures should answer this.
- [ ] **44. what is the exact formula for positional encoding?** (unanswerable)
  None of the six lectures should answer this.
- [ ] **45. who won the 2022 football world cup?** (unanswerable)
  None of the six lectures should answer this.
- [ ] **46. what is this video about?** (overview)
  Summary of [Gradient descent](https://youtu.be/IHZwWFHWa-w)
- [ ] **47. summarise this lecture** (overview)
  Summary of [Backpropagation](https://youtu.be/Ilg3gGewQ5U)
- [ ] **48. is video mein kya sikhaya gaya hai?** (overview)
  Summary of [Backpropagation calculus](https://youtu.be/tIeHLnjs5U8)
- [ ] **49. what are the main points of this video?** (overview)
  Summary of [Transformers](https://youtu.be/wjZofJX0v4M)
- [ ] **50. iss lecture ka short summary do** (overview)
  Summary of [Attention](https://youtu.be/eMlx5fFNoYc)
