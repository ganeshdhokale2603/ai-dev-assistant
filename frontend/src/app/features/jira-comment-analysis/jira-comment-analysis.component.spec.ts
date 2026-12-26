import { ComponentFixture, TestBed } from '@angular/core/testing';

import { JiraCommentAnalysisComponent } from './jira-comment-analysis.component';

describe('JiraCommentAnalysisComponent', () => {
  let component: JiraCommentAnalysisComponent;
  let fixture: ComponentFixture<JiraCommentAnalysisComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [JiraCommentAnalysisComponent]
    })
    .compileComponents();
    
    fixture = TestBed.createComponent(JiraCommentAnalysisComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
