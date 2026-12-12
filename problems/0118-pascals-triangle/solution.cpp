class Solution {
public:
    vector<vector<int>> generate(int numRows) {
        
      vector<vector<int>> results;

      for ( int i = 0; i < numRows; i++)
      {
        vector<int> result;
        for(int j = 0; j <= i; j++)
        {
          if (i == 0 || j == 0 || j == i)
          {
            result.push_back(1);
          }
          else{
            result.push_back(results[i - 1][j - 1] + results[i - 1][j]);
          }
        }
        
      results.push_back(result);
      }
      return results;
    }
};